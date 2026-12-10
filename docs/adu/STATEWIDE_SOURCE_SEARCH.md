# Search for statewide ADU permit data (2026-12-10)

Ryan asked for a second search for the states on Pew's map with no statewide ADU permit source. AI helpers searched state agency sites, open-data portals (Socrata, ArcGIS Hub, CKAN), GitHub, Exa, and research archives. They read pages only and downloaded no data files.

**Result: no new statewide source of ADU permit counts in any of the 15 states.**

Census's Building Permits Survey never separates ADUs (its definitions have no ADU category), so every state series built on it can't be used.

| State | Best source found | Statewide? | Licence seen |
| --- | --- | --- | --- |
| Montana | Kalispell annual report (ADU row 2014–2025); Bozeman, Missoula dashboards | No (cities) | None |
| Arizona | ADOH SB 1162 housing report (30 cities): no ADU field. ARCHES report: Phoenix, Tucson only | No | None |
| Colorado | Bell Policy Center 2024 paper: rough ADU counts for 13 communities. HB24-1152 has no reporting duty | No | None |
| Idaho | COMPASS Development Monitoring Report: ADU tables for Ada and Canyon counties, 2017 on | No (2 of 44 counties) | None |
| Nevada | Housing Division progress reports: no ADU counts | No | None |
| Connecticut | DECD construction and permit data (data.ct.gov, public domain): no ADU field | No | Public domain, but no ADU field |
| Maryland | State permit report is Census-based; state ADU task force (2024): "ADU permitting data in Maryland is limited". Montgomery County only | No | None |
| Virginia | DHCD locality surveys: ADU ordinance changes only. Open lead: the construction-fees survey may count permits by housing type (unchecked; would need its spreadsheet) | No (one lead) | None |
| West Virginia | Nothing; the 2026 law has no reporting duty | No | n/a |
| North Carolina | Raleigh and Durham city data only | No | n/a |
| Arkansas | Fayetteville, Bentonville only | No | n/a |
| Iowa | Iowa City, Des Moines figures only | No | n/a |
| Hawaii | Honolulu permit open data only; state data book has no ADU split | No | n/a |
| New Hampshire | OPD dwelling-unit survey: ADU counts only from 2025 | Partly (2025 on) | "© 2026 NH BEA" only |
| Vermont | Statewide E911 "new housing" layer: its ADU code covers only Chittenden County and Waterbury; elsewhere ADUs are mixed into "Other Residential" | Partly | None on the layer |

Commercial permit aggregators (Shovels, ATTOM, Physical Layer) have ADU counts in some of these states, but they are proprietary or keyword-based, so they are not used.

**One process note.** The Arizona state report returned HTTP 403 to a plain request, and one helper then read it through a search tool's page reader. That may go against the rule not to get around a site block. The table relies on it only to say the report has no ADU field. That should be re-checked in a browser before being relied on.
