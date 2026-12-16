import csv
import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import threading
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "skills/openbrewerydb-brewery-discovery/scripts/compare_inventory.py"
FIXTURES = ROOT / "tests/fixtures"
SPEC = importlib.util.spec_from_file_location("compare_inventory", SCRIPT)
HELPER = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(HELPER)


def normalize(**overrides):
    row = {
        "name": "Example Brewing",
        "address_1": "12 Main Street",
        "city": "Postal Town",
        "state_province": "Vermont",
        "postal_code": "05060",
        "country": "United States",
    }
    row.update(overrides)
    return HELPER.normalize_row(row, "test.csv", 2)


class InventoryInputTests(unittest.TestCase):
    def run_cli(self, inventory, dataset, *, input=None):
        return subprocess.run(
            [sys.executable, str(SCRIPT), str(inventory), str(dataset)],
            input=input, capture_output=True, text=True, timeout=15,
        )

    def test_stdin_matches_file_input_without_creating_inventory_file(self):
        contents = (FIXTURES / "inventory.csv").read_text(encoding="utf-8")
        file_result = self.run_cli(FIXTURES / "inventory.csv", FIXTURES / "dataset")
        stdin_result = self.run_cli("-", FIXTURES / "dataset", input=contents)
        self.assertEqual(0, stdin_result.returncode, stdin_result.stderr)
        self.assertEqual(0, file_result.returncode, file_result.stderr)
        stdin_report = json.loads(stdin_result.stdout)
        file_report = json.loads(file_result.stdout)
        self.assertEqual("<stdin>", stdin_report["meta"]["inventory_csv"])
        self.assertEqual(
            "<stdin>", stdin_report["external_candidates"][0]["external"]["source_file"]
        )
        self.assertEqual(2, stdin_report["external_candidates"][0]["external"]["row_number"])
        # Only the inventory provenance should differ between input methods.
        file_report["meta"]["inventory_csv"] = "<stdin>"
        for candidate in file_report["external_candidates"]:
            candidate["external"]["source_file"] = "<stdin>"
        self.assertEqual(file_report, stdin_report)

    def test_stdin_accepts_utf8_bom(self):
        contents = (FIXTURES / "inventory.csv").read_text(encoding="utf-8")
        result = self.run_cli("-", FIXTURES / "dataset", input="\ufeff" + contents)
        self.assertEqual(0, result.returncode, result.stderr)
        self.assertGreater(json.loads(result.stdout)["meta"]["external_record_count"], 0)

    def test_stdin_reports_validation_errors_without_tracebacks(self):
        for contents, error in (
            ("", "has no header"),
            ("name,city\n", "has no brewery records"),
            ("city\nTown\n", "has no name column"),
            ("name,city\nExample,Town,extra\n", "more values than the header"),
        ):
            with self.subTest(error=error):
                result = self.run_cli("-", FIXTURES / "dataset", input=contents)
                self.assertEqual(2, result.returncode)
                self.assertIn(error, result.stderr)
                self.assertIn("<stdin>", result.stderr)
                self.assertNotIn("Traceback", result.stderr)
                self.assertEqual("", result.stdout)

    def test_unknown_source_columns_survive_cli_output(self):
        contents = (
            "name,city,license_status,license_class,license_end_date,license_note,source_id\n"
            "Example,Town,Expired,Malt Manufacturer,2026-04-30,Review only,LP-123\n"
        )
        result = self.run_cli("-", FIXTURES / "dataset", input=contents)
        self.assertEqual(0, result.returncode, result.stderr)
        external = json.loads(result.stdout)["external_candidates"][0]["external"]
        self.assertEqual("LP-123", external["record"]["source_id"])
        self.assertEqual({
            "license_status": "Expired",
            "license_class": "Malt Manufacturer",
            "license_end_date": "2026-04-30",
            "license_note": "Review only",
        }, external["source_metadata"])
        self.assertNotIn("license_status", external["record"])

    @unittest.skipUnless(hasattr(os, "mkfifo"), "named pipes require mkfifo")
    def test_named_pipe_input(self):
        contents = (FIXTURES / "inventory.csv").read_text(encoding="utf-8")
        with tempfile.TemporaryDirectory() as directory:
            fifo = Path(directory) / "inventory.csv"
            os.mkfifo(fifo)

            def write_inventory():
                with fifo.open("w", encoding="utf-8") as handle:
                    handle.write(contents)

            writer = threading.Thread(target=write_inventory, daemon=True)
            writer.start()
            result = self.run_cli(fifo, FIXTURES / "dataset")
            writer.join(timeout=5)
            self.assertFalse(writer.is_alive())
            self.assertEqual(0, result.returncode, result.stderr)
            self.assertGreater(json.loads(result.stdout)["meta"]["external_record_count"], 0)

    def test_missing_path_remains_a_clean_error(self):
        with tempfile.TemporaryDirectory() as directory:
            result = self.run_cli(Path(directory) / "missing.csv", FIXTURES / "dataset")
        self.assertEqual(2, result.returncode)
        self.assertIn("inventory CSV not found", result.stderr)
        self.assertNotIn("Traceback", result.stderr)


class LocationRepresentationTests(unittest.TestCase):
    def test_exact_street_postal_and_identity_allow_different_localities(self):
        for licensed, published in (
            ("St. Albans", "Saint Albans"),
            ("Essex", "Essex Junction"),
            ("Braintree", "Randolph"),
            ("Tunbridge", "Chelsea"),
            ("Newport Town", "Newport"),
        ):
            with self.subTest(licensed=licensed):
                left = normalize(city=licensed, address_1="12 Main Street Suite 4")
                right = normalize(city=published, address_1="12 Main St", postal_code="05060-1234")
                self.assertTrue(HELPER.represents_location(left, right))
                self.assertTrue(any("city/locality differs" in flag for flag in HELPER.review_flags(left, right)))
                self.assertEqual(licensed, left["record"]["city"])
                self.assertEqual(published, right["record"]["city"])

    def test_alternate_name_or_website_can_supply_identity(self):
        right = normalize()
        left = normalize(name="Legal Entity", trade_name="Example Brewing", city="Municipality")
        self.assertTrue(HELPER.represents_location(left, right))
        right = normalize(website_url="https://www.example.test")
        left = normalize(name="Legal Entity", website_url="https://example.test/visit", city="Municipality")
        self.assertTrue(HELPER.represents_location(left, right))

    def test_fallback_does_not_hide_siblings_successors_or_unrelated_regions(self):
        right = normalize(website_url="https://example.test")
        for overrides in (
            {"address_1": "99 Main St"},  # same brand, same ZIP, different premises
            {"postal_code": "05061"},
            {"postal_code": ""},
            {"state_province": "New Hampshire"},
            {"state_province": ""},
            {"country": "Canada"},
            {"country": ""},
            {"name": "Successor Business"},  # same premises is not identity
            {"name": "Example Brewin"},  # fuzzy name is not exact identity
            {"address_1": ""},
        ):
            with self.subTest(overrides=overrides):
                left = normalize(city="Municipality", **overrides)
                self.assertFalse(HELPER.represents_location(left, right))
        left = normalize(
            city="Municipality", address_1="99 Main St", website_url="https://example.test"
        )
        self.assertFalse(HELPER.represents_location(left, right))

    def test_po_box_does_not_enable_locality_fallback(self):
        self.assertFalse(HELPER.represents_location(
            normalize(city="Municipality", address_1="PO Box 12"),
            normalize(address_1="PO Box 12"),
        ))

    def test_metadata_is_not_used_for_scoring(self):
        left = normalize()
        with_metadata = normalize(license_status="Active", license_note="closed", arbitrary="value")
        self.assertEqual(
            HELPER.compare(left, normalize()), HELPER.compare(with_metadata, normalize())
        )
        self.assertEqual(HELPER.review_flags(left, normalize()), HELPER.review_flags(with_metadata, normalize()))

    def test_cli_reverse_suppresses_only_verified_location_and_keeps_review_flag(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            data = root / "data"
            data.mkdir()
            fields = list(normalize()["record"])
            with (data / "vermont.csv").open("w", newline="") as handle:
                writer = csv.DictWriter(handle, fieldnames=fields)
                writer.writeheader()
                writer.writerow(normalize(id="match")["record"])
                writer.writerow(normalize(id="sibling", address_1="99 Main St")["record"])
                writer.writerow(normalize(
                    id="successor", name="Successor Business", address_1="12 Main St"
                )["record"])
            result = subprocess.run(
                [sys.executable, str(SCRIPT), "-", str(root), "--reverse-scope", "region"],
                input=(
                    "name,address_1,city,state_province,postal_code,country\n"
                    "Example Brewing,12 Main Street,Municipality,Vermont,05060,United States\n"
                ), capture_output=True, text=True, check=True, timeout=15,
            )
        report = json.loads(result.stdout)
        self.assertEqual(
            {"sibling", "successor"},
            {item["record"]["id"] for item in report["reverse_unmatched_dataset_records"]},
        )
        candidate = report["external_candidates"][0]
        self.assertEqual("likely_match", candidate["classification"])
        self.assertTrue(candidate["review_required"])
        self.assertTrue(any("city/locality differs" in flag for flag in candidate["review_flags"]))


if __name__ == "__main__":
    unittest.main()
