# TOD study places: can we rehost a fallback copy? (terms read 2026-12-14)

## The question

- **Ryan (2026-12-14, 17:44 and 17:52 UTC):** make rehosted fallback copies for the places, like Charlotte's. Leave out any city or county whose terms prohibit it or make it a risk. Cite the source and the date checked.
- **Ryan's ruling on "commercial" (2026-12-14):** entering an academic challenge with a nonprofit is not commercial use. Commercial means selling the data.
- **Standard:** the contest rules as written (`audit/contest_rules_vs_terms_test_2026-12-11.md`). A rehost needs terms that allow redistribution (organizers' email of 2026-12-10, option 1).

## How this was checked

- Each publisher's terms page or dataset licence field was read on 2026-12-14. AI helpers did the reading. Each quote below is from the page named.
- A copy holds only derived, de-identified tables: no parcel ids, addresses, owners, coordinates, stop ids, land use or values. The copies follow the Charlotte model (`reference/rehosted/tod_charlotte/`).
- Each copy keeps its sources' own terms, in its own folder, with a LICENSE file and a credit README. The repository's Apache-2.0 licence does not cover them.
- None of this is legal advice.

## Result

| Place (cases) | Sources in the copy | Terms that allow redistribution | Verdict |
|---|---|---|---|
| Denver (2018) | Denver open data: parcels, permits, zone map amendments, rail stations | Denver Open Data Catalog: "You are free to copy, distribute, transmit and adapt the data ... as long as you credit the 'City of Denver Open Data Catalog' and clearly indicate the license terms of this work (CC BY 3.0)" | **Rehost** (CC BY 3.0) |
| Portland (2020) | PortlandMaps: permits, taxlots, zoning archive, Better Housing by Design changes, MAX and streetcar stops; 2010 Census blocks | City of Portland Terms of Use for Open Data, section VI: Data "are made available under the Public Domain Dedication and License v1.0" | **Rehost** (PDDL 1.0) |
| Seattle (Mount Baker 2014, Othello 2012; Roosevelt 2012 post hoc) | King County Assessor and parcels; City of Seattle zoning and zoning history; BTS National Transit Map stops | King County: "you are hereby permitted by King County to copy, distribute, and otherwise use the information with one exception: no one is permitted to sell this information". Seattle zoning item licence: PDDL. SDCI permits (data.seattle.gov 76t5-zqzr, which set the matched permit years): Seattle Open Data Policy OD-1, section 1.D, "without registration requirement, license requirement or restrictions on their use"; portal licence "Public Domain". | **Rehost** (King County terms, no sale; PDDL) |
| San Francisco (Balboa Park 2009, Glen Park 2012; post hoc) | DataSF: parcels, assessor roll, zoning and height snapshots, permits; National Transit Map stops | DataSF Terms of Use, section IX: Data "is made available under the Public Domain Dedication and License v1.0". Section VI bars re-identifying people; the copy holds no personal data. | **Rehost** (PDDL 1.0) |
| Salt Lake City (2010) | UGRC Housing Unit Inventory; Salt Lake County LIR parcels; SLC zoning (2020 snapshot); National Transit Map stops | UGRC: "UGRC licenses our data and services under a Creative Commons Attribution 4.0 International License". Redistributions "must include credit to UGRC, a link to the CC BY 4.0 license, and a note of any changes", plus UGRC's disclaimer unmodified. Item metadata read 2026-12-14: Housing Unit Inventory (item bbdc6286…) and Salt Lake County Parcels LIR (item 6f900727…) both give the UGRC disclaimer and "This work is licensed under a Creative Commons Attribution 4.0 International License"; no other terms. | **Rehost, with a caveat** (CC BY 4.0). Caveat: the zoning layer is a consultant's (Jacobs) ArcGIS Online copy with no licence. The copy keeps only a yes/no "in the TSA zones" flag per lot, which records the city's adopted zoning map (public law). |
| Saint Paul (2011) | City of Saint Paul parcel layer ("Parcel Boundaries", with Ramsey County values); Saint Paul principal zoning snapshots; National Transit Map stops | Parcel item 307cf26d…: licence field blank. Zoning item 8cacff00…: licence field says only "My Use Limitations". Neither layer is in the city's open data catalog (information.stpaul.gov feed), where other layers say "Public Domain". Ramsey County's own parcel layer says "Use constraints: None", but the copy would be built from the city's layer. | **Not rehosted** (no stated licence for the layers used; live fetch only). Note: `docs/tod/TOD_SOURCE_TERMS_CHECK.md` recorded the zoning licence as "Public Domain" on 2026-12-10; the item read today says only "My Use Limitations". |
| Austin (2009, city land-use swap) | City of Austin permits and Land Use Inventory Detailed; reform map (already committed); MetroRail stations (city layer) | City of Austin Open Data Portal Terms of Use: "Unless otherwise noted in metadata, datasets ... are in the public domain" | **Rehost, with a caveat** (public domain). Caveats: (1) the land-use layer says "The polygon geography is taken from appraisal district parcel layers merged together", and the appraisal district bans bulk download (Ryan already accepted this for use); (2) the MetroRail stations layer has no licence field. The copy keeps only lot acres and distance bands, not shapes or stop points. |
| Charlotte (2019) | City of Charlotte rezonings; Mecklenburg County permits and parcels | CC BY-NC-SA 4.0 (already rehosted 2026-12-11, `reference/rehosted/tod_charlotte/`) | **Already rehosted** (NC-SA kept) |
| New York (23 rezonings) | DOB filings (open data); MapPLUTO archive years (DCP BYTES) | MapPLUTO archive pages: nyc.gov site terms, "All rights are reserved" | **Not rehosted** (live fetch only) |
| Philadelphia (83 rezonings) | L&I permits, zoning, parcels | Dataset licence "City of Philadelphia License": the City "reserves all rights in the database". Executive Order 1-12 favours reuse, which covers live use, not a rehost. | **Not rehosted** (live fetch only) |
| Chicago (2015) | Cook County Assessor files and parcels; City of Chicago zoning | Cook County GIS conditions of use (secondary copy: quoted on the OpenStreetMap wiki page for Cook Central, because the county's page could not be reached): "you are not entitled to repackage, resell or distribute this information without the written permission of the Cook County Board of Commissioners." (The City of Chicago's own terms would allow it, with a disclaimer.) | **Not rehosted** (live fetch only) |

## Count

The 11 original slots (set 1) are New York, Philadelphia, Chicago, Denver, Portland, Salt Lake City, Saint Paul, Charlotte, Austin, Seattle Mount Baker and Seattle Othello.

| Status | Slots | Count |
|---|---|---:|
| Already rehosted (2026-12-11) | Charlotte | 1 |
| Rehosted today, clear terms | Denver, Portland, Mount Baker, Othello | 4 |
| Rehosted today, with a caveat | Salt Lake City, Austin | 2 |
| **Original slots with a copy** | | **7 of 11** |
| Not rehosted (live fetch only) | New York, Philadelphia, Chicago, Saint Paul | 4 |
| Post hoc cases rehosted (set 3) | Roosevelt, Balboa Park, Glen Park | 3 |

- **If Ryan drops the two caveat places too:** 5 of 11 original slots have a copy (Charlotte, Denver, Portland, Mount Baker, Othello).
- **What a missing copy means:** if a live fetch fails for New York, Philadelphia, Chicago or Saint Paul, that place is left out of the run and flagged. It is not replaced.

## Sources read (2026-12-14)

| Publisher | Page |
|---|---|
| City and County of Denver | https://denvergov.org/opendata/termsofuse |
| City of Portland | https://www.portlandmaps.com/bps/arpa/tos.pdf (Terms of Use for Open Data, v1.0) |
| King County | https://kingcounty.gov/services/gis/Maps/terms-of-use.aspx |
| City of Seattle (zoning item dd29065b…) | https://www.arcgis.com/sharing/rest/content/items/dd29065b5d01420e9686570c2b77502b (licence: PDDL) |
| City of Seattle Open Data Policy OD-1 | https://www.seattle.gov/documents/Departments/Tech/OpenData/COS_OpenDataPolicy.pdf (section 1.D) |
| DataSF | https://sf.gov/reports/april-2017/datasf-terms-use |
| UGRC (Utah) | https://gis.utah.gov/documentation/policy/license/ |
| UGRC Housing Unit Inventory | https://gis.utah.gov/products/sgid/planning/housing-unit-inventory |
| City of Saint Paul data catalog | https://information.stpaul.gov/api/feed/dcat-us/1.1.json |
| Saint Paul parcel item | https://www.arcgis.com/sharing/rest/content/items/307cf26dd9dc42c5bea1ec076804ec22 (licence blank) |
| Saint Paul zoning item | https://www.arcgis.com/sharing/rest/content/items/8cacff006bf54102b0642b9a01c0614a (licence "My Use Limitations") |
| Ramsey County parcels | https://gis.ramseycountymn.gov/server/rest/services/Cadastral/CAD_AttributedParcelPoly_ViewOnly/MapServer/0/iteminfo |
| City of Austin | https://data.austintexas.gov/stories/s/ranj-cccq (read 2026-12-11, recorded in `scripts/station_cases/cluster_west.py`); land-use layer https://services.arcgis.com/0L95CJ0VTaxqcmED/ArcGIS/rest/services/PLANNINGCADASTRE_land_use_inventory/FeatureServer/0 |
| City of Chicago | https://www.chicago.gov/city/en/narr/foia/data_disclaimer.html |
| Cook County GIS conditions of use | quoted on https://wiki.openstreetmap.org/wiki/Illinois/Cook_Central (the county's own page could not be reached from the checking machine) |
| Cook County GIS Open Data Ordinance (2013) | https://www.cookcountyil.gov/news/county-eliminates-charge-gis-data |
| New York, Philadelphia | as recorded in `docs/tod/TOD_SOURCE_TERMS_CHECK.md` (read 2026-12-10) |

## How the copies are used

- `missing_middleware/tod/rehosted_fallback.py` builds and loads them. Charlotte keeps `missing_middleware/tod/charlotte_fallback.py`.
- The station model (`scripts/run_tod_station_model.py`) reads a copy when `--use-fallback` is passed, or when that place's counted tables are missing or unreadable. Each use prints `[FALLBACK]` with the licence and writes a dated row to `reference/fetch_status.csv`.
- The copies carry the big-lot check's inputs (R1 flag; R4 unit counts for Denver and Portland), so R1–R4 run the same on a copy as on the counted tables. `tests/test_tod_rehosted_fallback.py` checks this where the counted tables exist.
- Like Charlotte's copy, these feed the station model's central only. The fake-stops draw needs the counted tables (it reads stop ids, which a copy does not keep). So a run on copies keeps the last counted fake-stops range, with a dated flag.
- R2 (same building, two records) needs lot points. For Denver, where R2 runs, the build stores which events R2 zeroed on the counted table (events column `r2_zeroed`), and the check applies that at R2's place in the rule order (audit 2026-12-14).
- The San Francisco copies (post hoc cases, built from candidate variant files) are not read by the station model's counted path. They can be loaded with `rehosted_fallback.load(case)`; the study-set run would need wiring to use them.

## Audit review (2026-12-14)

- `audit/tod_rehost_fallback_review_2026-12-14.md`: terms ACCEPT; folders ACCEPT; one blocking code fix (R2 for Denver, done as above) and the notes in this section, all done.
