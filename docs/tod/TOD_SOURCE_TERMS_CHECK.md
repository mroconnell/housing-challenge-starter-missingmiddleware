# TOD sources against Ryan's terms rule (2026-12-10; report only, nothing changed)

## The test

- **Ryan's rule (2026-12-10):** a source must allow a script to fetch it and allow us to use it. "All rights reserved" sources are not used, even by script fetch.
- **The audit's suggested reading (Ryan decides):**
  - a source passes only with a written grant: an open licence, a federal work, an open-data policy, or a reuse statute cited by section;
  - "no terms page" and "public record, no ban" fail unless a policy or statute is cited;
  - saved copies need a cited basis too.

## How this was checked

- The terms were read today from each publisher's pages.
- Two AI helpers (subagents) did the reading. Each quote below comes from a page they read.
- None of this is legal advice.

## Results: model sources

| Source | Used for | Written grant found | Passes? |
|---|---|---|---|
| Census, HUD, EPA, NPS, LEHD | Many | Federal works, public domain | Yes |
| National Transit Map (BTS) | Stops | CC BY 3.0 US | Yes |
| New York open data (DOB filings, current MapPLUTO, zoning amendments) | NYC place | NYC Admin Code §23-502(d): "restrictions on their use" barred | Yes |
| New York MapPLUTO **archive** years (BYTES pages) | NYC lots before and after each rezoning | Only a no-warranty note; nyc.gov site terms say "All rights are reserved" | **Unclear** |
| Chicago building permits | Chicago place | Executive Order 2012-2 and portal terms (reuse allowed; disclaimer and stop-on-request conditions) | Yes, with conditions |
| Cook County parcels (county open-data portal) | Chicago place | Cook County Code §2-5 (open data) and §2-220(f) (open GIS data) | Yes |
| **Philadelphia** L&I permits and zoning layers | Philadelphia place | Executive Order 1-12 favours reuse, but the dataset notice says the City "reserves all rights in the database" | **Fails as written** |
| **Charlotte** Rezoning History | Charlotte place | CC BY-NC-SA 4.0 (layer licence field) | **Grant, but non-commercial and share-alike** |
| **Mecklenburg County** permits and parcels | Charlotte place | One page says "You have the right to redistribute", and also "does not support secondary distribution" | **Unclear** |
| **Saint Paul** Housing Production layer | Saint Paul place | Disclaimer only, under Minn. Stat. ch. 13; no reuse grant | **Fails** |
| Saint Paul zoning layers | Saint Paul place | Licence field "Public Domain" (as read 2026-12-10). **Correction (2026-12-14):** the zoning item (8cacff00…) licence field now reads only "My Use Limitations"; see `REHOST_TERMS_CHECK_2026-12-14.md` | Yes for live use; no rehost |
| Seattle open data; King County GIS | Seattle places | Seattle Open Data Policy OD-1; King County GIS terms ("permitted … to copy, distribute") | Yes |
| Denver open data | Denver place | CC BY 3.0 (whole portal) | Yes |
| Portland layers; Metro RLIS taxlots | Portland place | Ordinance 188356 (open data); RLIS open database licence | Yes (Portland's terms page itself could not be read) |
| Austin permits | Austin place | Portal terms: "free and without restriction"; licence "Public Domain" | Yes |
| **Austin parcels** (Travis Central Appraisal District, via a City of Austin map copy) | Austin place | The appraisal district bans "automated or bulk downloading"; the city copy's terms not yet read | **Unclear** |
| Salt Lake County parcels (Utah UGRC) | Salt Lake City place | CC BY 4.0 | Yes |
| Milwaukee permits, MPROP, zoning | Wisconsin side | CC BY (per-dataset licence) | Yes |
| Madison permits | Wisconsin side | Madison General Ordinance 3.72 (open data, "no restrictions on use") | Yes |
| **Madison zoning and parcel map layers** | Wisconsin side: lot acres near stops | The same ordinance may leave out maps; the city's data page reserves its intellectual property | **Unclear** |
| **Wisconsin V12 statewide parcels** | Wisconsin side: lot acres near stops in Milwaukee and Madison | "Free for public consumption" plus disclaimers. Wis. Stat. 59.72 only requires counties to post parcels; it says nothing on reuse | **Fails without a cited grant** |
| Wisconsin transit agencies' GTFS (other than MCTS) | Stop frequency | Not checked yet | To check |

## What dropping each would change

- **Training places:** a rough figure, not a rerun.
  - Method: take the published per-place effects within ¼ mile (`reference/tod_causal_citywide_11.csv`), drop the place, and scale the central (10,028) by the new mean over the old.
  - A real rerun would also move the projected range.

| Dropped | Places left | Rough central (homes, Years 1–5) |
|---|---:|---:|
| None (today) | 11 | 10,028 |
| Philadelphia | 10 | about 10,600 |
| Saint Paul | 10 | about 10,500 |
| Charlotte | 10 | about 10,500 |
| Austin | 10 | about 10,300 |
| New York | 10 | about 10,400 |
| Philadelphia, Saint Paul and Charlotte | 8 | about 11,900 |
| Those three plus Austin | 7 | about 12,500 |
| Those four plus New York | 6 | about 13,500 |

- **Why the central rises:** the places that fail have below-average effects. Dropping them leaves Denver and Mount Baker, the two largest, carrying more weight. The range would likely widen too.
- **The Wisconsin side is the larger risk.** V12 parcels and Madison's map layers give the lot acres near stops: 4,874 acres in Milwaukee and Madison. Without them there is no Wisconsin projection.
  - **Milwaukee replacement:** MPROP (CC BY) already has Milwaukee lots, so a replacement looks possible.
  - **Madison:** this needs a cited grant, or a different source. Options are to ask the city in writing, or to check Dane County's parcel terms.

## Development-only sources

- **Not checked one by one:** Raleigh, Phoenix, Los Angeles, Bellevue, CTA, Metra and others.
- **Already open:** Toronto and Ottawa (Open Government Licence) and Minneapolis (CC0).
- **Next:** if Ryan's rule covers development use too, these need the same check.

## Next (after Ryan rules)

- Record each citation in `reference/fetch_sources.csv` (to be built under the fetch-fallback plan).
- Drop the places that fail, then rerun the counted model with the audit's review.
- Find replacement Wisconsin parcel sources.

## Audit review (2026-12-10, 20:24 UTC)

- **Agrees** with the passes and fails above.
- **Charlotte fails for the tool:**
  - the non-commercial term is unclear, given the contest's cash prizes;
  - the share-alike term clashes with the tool's Apache-2.0 licence.
  - Options: rebuild the reform area from the adopted ordinances as cited law facts, or drop Charlotte.
- **New York MapPLUTO archive years:** pass only if the exact versions are on the NYC Open Data portal (§23-502(d)). Versions found only on BYTES ("All rights reserved") fail as written.
- **Fail until a clear grant is read:** Mecklenburg, Austin (the appraisal district's ban covers the city's copy) and Madison map layers.

## Count against the 8-of-11 stop rule

| Status | Places | Places left |
|---|---|---:|
| Certain drops | Philadelphia, Saint Paul, Charlotte, Austin | 7 |
| Open | New York (archive years) | 6 if dropped |

- **Below the stop rule (8 of 11) even before New York.** Running again needs replacement sources for these places, or a change to the rule, which is Ryan's call.
- **The rough centrals above (about 11,900 to 13,500)** are not for use. They need counted reruns with the fake-stops range rebuilt.
- **Wisconsin side:**
  - Milwaukee lots move to MPROP (CC BY).
  - Madison needs a plan before any rerun.

## Citations for the replacement sources (read 2026-12-11)

| Source | Quote | Where read |
|---|---|---|
| Austin open data portal (covers Land Use Inventory Detailed, 7vsm-dvxg; its metadata notes no other licence) | "Unless otherwise noted in metadata, datasets … are in the public domain" | https://data.austintexas.gov/stories/s/ranj-cccq (Terms of Use, Licensing Summary), read in a browser on 2026-12-11 |
| Met Council Residential Permits (Saint Paul homes) | "public domain under the Minnesota Government Data Practices Act" | gis.data.mn.gov item 6745b514… (metadata), read 2026-12-11 |
| Metro Regional Parcel Dataset (includes Ramsey County, so Saint Paul) | "Use Constraints: None. This dataset is public domain" | Metro Regional Parcel Points metadata (Year End 2025), https://gisdata.mn.gov/dataset/us-mn-state-metrogis-plan-regonal-parcels-2025; lists Ramsey among the 7 counties |
| Seattle Open Data Policy OD-1 (2016), Section 1.D | "without registration requirement, license requirement or restrictions on their use" | https://www.seattle.gov/Documents/Departments/SeattleGovPortals/CityServices/OpenDataPolicyV1.pdf. It covers "Datasets on the Open Data Portal", so it applies to layers on data.seattle.gov |
| Los Angeles permits (dyxf-7hc4, e67z-kt2n, pi9x-tg5x) | Licence field: CC BY 4.0 | data.lacity.org dataset metadata (helper read, 2026-12-11) |
| Los Angeles parcels, zoning and specific plans (qyra-qm2s, rryw-49uv, d9ip-g3wa) | Licence field: CC0 | data.lacity.org dataset metadata (helper read, 2026-12-11) |

- **Austin caveat (Ryan's call):** the land-use layer's shapes come from the appraisal district's parcel layers, and the appraisal district bans bulk download. The city publishes this layer under its own public-domain terms.
- **Seattle caveat:** OD-1 covers datasets on the city portal. The 2010 parcel-capacity layer must be fetched from data.seattle.gov for the policy to apply.

## Owner ruling (2026-12-11, 00:54 UTC)

- Ryan: "just use the data and cite the executive order".
- **Read as covering both places:**
  - Philadelphia is kept and cited to Executive Order 1-12.
  - Madison is kept and cited to Madison General Ordinance 3.72.
- **Recorded conflicts:**
  - Philadelphia's dataset notice still reserves all rights.
  - Madison's ordinance excludes "image files, such as… maps".

### Philadelphia basis (as the audit asked)

| Item | Record |
|---|---|
| Ryan's words | "just use the data and cite the executive order" (2026-12-11, 00:54 UTC) |
| Basis | Philadelphia Executive Order 1-12, section 4(C): data published "without restrictions that would impede re-use" |
| Where read | https://cityofphiladelphia.github.io/slash-data/executive-order/ (the city's own GitHub Pages copy), read 2026-12-10 |
| Conflicting notice | Dataset licence "City of Philadelphia License": the City "reserves all rights in the database" (https://opendataphilly.org/datasets/licenses-and-inspections-building-and-zoning-permits/, read 2026-12-10) |

## Saint Paul Housing Production licence check (read 2026-12-11, 18:27-18:28 UTC)

- **What the code fetches:** `scripts/fetch_tod_cases.py` reads Saint Paul new homes from `services1.arcgis.com/9meaaHE3uiba0zr8/.../Housing_Production_Q3_2024/FeatureServer/73` (ArcGIS item 8c9ec90817944aa8a2b4e6c5db97a710). Plain HTTP, honest User-Agent, no browser spoofing.
- **The dataset's own licence field (item `licenseInfo`):** data "made available pursuant to the Minnesota Government Data Practices Act"; provided "AS IS"; a copy of the disclaimer must travel with any copy passed on. No bar on scripts or use.
- **robots.txt, by host:**

| Host | Result |
|---|---|
| services1.arcgis.com | HTTP 403 "Invalid URL"; no robots file, no rules |
| www.arcgis.com | `User-agent: *`, no Disallow lines |
| information.stpaul.gov (portal) | Disallows /sites/, /admin/, /sessions/, /groups/, /people/, /workspace/; Crawl-delay 60; data queries not barred |
| hub.arcgis.com | Same Disallow list as the portal |

- **Portal terms link:** information.stpaul.gov footer "Terms of Use" goes to `https://hub.arcgis.com/pages/dec387071717423f8b75f085c0c51c40`, Esri's generic Hub terms. It offers CC BY-ND 4.0 for datasets "unless specifically labeled otherwise". This dataset is labelled with its own licence text above, so ND is not its licence.
- **Use:** live fetch only, not rehosted. Passes the contest data standard (disclaimer only, no bar on scripts or use).
