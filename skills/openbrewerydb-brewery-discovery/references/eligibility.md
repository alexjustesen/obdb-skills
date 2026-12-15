# Eligibility

Use the live Open Brewery DB documentation and contribution guidance as the final authority because dataset policy can change. This reference supplies discovery triage, not a replacement schema.

## Usually eligible for investigation

- A farm brewery, including one on a farm where the owners also live. See [farm breweries](#farm-breweries-are-the-exception).
- A brewery or brewpub producing beer at an identified location.
- A public taproom or additional brewery location when it independently fits current dataset policy.
- A cidery or other establishment explicitly covered by current Open Brewery DB policy.
- Planning or closed operations when the live dataset supports those statuses and reliable evidence establishes the facts.

## Requires verification

- Contract, alternating-proprietorship, or brand-only operations.
- Production facilities with no public-facing operation.
- Brewery-owned bars, restaurants, bottle shops, and taprooms that may not brew on site.
- Guild members whose membership class includes suppliers, distributors, enthusiasts, or allied businesses.
- Regulator records representing legal entities, warehouses, mailing addresses, duplicate licenses, or expired premises.
- Businesses described only by social media, maps, or an old directory.
- Temporarily closed, seasonal, mobile, virtual, or not-yet-open operations.

## Exclude or mark out of scope

- Entries outside the declared geographic boundary.
- Suppliers, distributors, wholesalers, equipment vendors, event companies, and membership organizations.
- Homebrewers and private/noncommercial clubs unless current policy explicitly includes them.
- Meaderies: producers that make only mead. Watch for them in cider and wine license classes (for example New Jersey's Cidery and Meadery class) and the TTB wine producer list. A brewery or cidery that also makes mead is still eligible as a brewery or cidery.
- Licensed breweries that appear to operate from a private home or residence, except farm breweries. See [home-based breweries](#home-based-breweries).
- Duplicate administrative/license entries for one physical operation.
- Leads with no reliable evidence of an eligible operation or location.
- Records whose source cannot be lawfully reused, when no independent permitted evidence can verify the candidate.

## Decision record

For each non-obvious candidate, record:

- The relevant current dataset policy.
- What is produced and where.
- Whether the location is public-facing and independently addressable.
- Operating/planning/closed status and evidence date.
- Relationship to parent brands and sibling locations.
- Inclusion or exclusion rationale and confidence.

Do not turn uncertainty into a missing-brewery claim. Put unresolved eligibility in `Status verification`; put confirmed ineligible or out-of-scope entries in `Exclusions`.

## Home-based breweries

Some licensed breweries operate from the owner's home. Connecticut testing found three in one state list. Exclude them even when the license is active.

Signs a premises is a home:

- The licensed address is a house on a residential street, with no commercial building.
- There is no taproom, public hours, retail, or tours, and the brewery's own site gives no visiting address.
- The license address matches the owner's mailing address.

Handling:

- List the entry under `Exclusions` with the reason "home-based" and the source's license or record ID. Do not include the street address or any person's name, in the report or in any issue text.
- If an existing dataset record appears to be home-based, report it under `Status verification` without the address and say that a maintainer should decide privately whether to clear the address or remove the record.
- If the brewery later opens a public taproom, it becomes eligible at the taproom's address.

### Farm breweries are the exception

Open Brewery DB includes farm breweries. Many sit on a working farm where the owners also live, so they can look home-based. Do not exclude them on that basis; research them instead.

A candidate is a farm brewery when its license class is a farm brewery license (for example, New York's Farm Brewery, Maryland's Class 8 Farm Brewery, or Massachusetts' Farmer Brewery) or its own site or social accounts describe it as a farm brewery.

Before reporting one as a missing brewery, confirm:

- It is operating, from the brewery's own site or social accounts, or dated news.
- How the public visits: a tasting room, taproom, farm stand, seasonal hours, or events. Record what you find and its date.
- The address the brewery itself publishes for visitors. Use that address, not the license address, when they differ.

Put farm breweries whose operation or public access is unconfirmed under `Status verification` with the open question, not under `Exclusions`. Never include a person's name. If the brewery publishes no visiting address, report the candidate without a street address and say so.
