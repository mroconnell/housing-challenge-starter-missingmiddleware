# TOD: every data source in use (2026-12-04)

Only sources that feed the tool's TOD numbers or screens today. Full rows with URLs, dates and checksums are in
[DATA_PROVENANCE.md](../DATA_PROVENANCE.md). Retired sources are listed at the end, once.

## 1. Wisconsin: where the law would apply

| Source | What we take | Who publishes it | Terms |
|---|---|---|---|
| National Transit Map | Stops, routes and agencies for 27 Wisconsin agencies | U.S. DOT (BTS) | CC BY 3.0 US |
| Agency GTFS schedules (15 agencies) | How often each route runs | Each agency | None stated; public records |
| Milwaukee County Transit GTFS | How often each route runs | MCTS, via a Mobility Database copy | MCTS developer terms |
| Statewide parcels (V12) | Lots near stops in 6 counties | Wisconsin DOA / State Cartographer | Public (Wis. Stat. 59.72) |
| Milwaukee zoning map | Zoning near stops | City of Milwaukee | CC BY |
| Milwaukee property file (MPROP) | Land values, homes per lot | City of Milwaukee | CC BY |
| Madison zoning map and parcels | Zoning, homes per lot | City of Madison | Public records |
| Madison TOD overlay | The city's own TOD district | City of Madison | City data policy |
| Zoning codes (Madison, Milwaukee) | Hand-coded density rules | The two cities | Public law |
| Census boundaries and blocks | Towns, cities, districts, homes | U.S. Census Bureau | Public domain |

## 2. The 11 places we measured the effect in

These set the central line (10,028 extra homes over Years 1-5) and the upper and lower lines.

| Place | Permits or new homes | Lots and zoning | Terms |
|---|---|---|---|
| New York | City building filings | Tax-lot archive, rezonings | NYC open data terms |
| Philadelphia | City permits | Zoning changes, parcels | Public records |
| Chicago | City permits | Cook County parcels, zoning | City and county terms |
| Charlotte | County permits | Rezonings, parcels | Public records |
| Saint Paul | City housing production | Zoning snapshots, parcels | Public records |
| Seattle (2 places) | City permits | Zoning history, parcels | Public domain |
| Austin | City permits | County parcels, city reform map | Public domain |
| Denver | City permits | City parcels, zoning changes | CC BY 3.0 |
| Portland | City permits | Regional tax lots, zoning | PDDL 1.0 |
| Salt Lake City | Utah housing inventory | County parcels, zoning | CC BY 4.0 |

Used for all 11 places:

| Source | What we take | Terms |
|---|---|---|
| National Transit Map and agency stop layers | Stop locations | CC BY 3.0 US or agency terms |
| Wikidata (saved copy) | Station opening years | CC0 |
| Census 2010 blocks | Homes before the reform | Public domain |
| Census job counts by block (LODES) | Jobs near stops | Public domain |
| EPA Smart Location Database | Transit access, density | Public domain |
| National Register of Historic Places | Historic sites | Public domain |
| Our hand check (committed) | Fixes to lots with 100+ new homes | Ours (Apache-2.0) |

## 3. Shown in the tool as supporting evidence

| Evidence on screen | Sources | Terms |
|---|---|---|
| Other reform cases (Raleigh, Phoenix, Toronto, Ottawa, Los Angeles, Bellevue, Minneapolis and others) | Each city's permits and zoning | Each city's open-data terms or public records |
| Broad check places (Los Angeles, San Diego, Honolulu and others) | Parcels, permits, reform areas | Each city's open-data terms or public records |
| Madison TOD overlay test | Madison permits, rezonings (Legistar) | Public records |
| Scale check against metro building records | Census permits survey, population estimates | Public domain |
| Whole-city net effect, matched cities | Census permits survey (places), agency GTFS, Census ACS | Public domain; agency terms |
| Why places differ | Census ACS (tracts), EPA Smart Location Database | Public domain |

## 4. Shared with the other reforms

- All-housing baseline (current law): owned by the baseline work; sources in DATA_PROVENANCE.md.
- Assembly and Senate district split: the ADU tool's district crosswalk (Census and Legislature maps).

## Left out: no longer used

- Metra and TheBus schedules (dropped 2026-12-04, terms).
- GTFS trips per hour for the 11 places (kept in a table, no tool number uses it).
- Cost-method inputs (HUD cost limits, CBRE cap rate, IREM expenses, ACS rents by building age).
- OpenStreetMap (never used for TOD results).
- Studies not shown in the tool: California AB 2097 test, Chicago "L" ridership test, shift tests.
