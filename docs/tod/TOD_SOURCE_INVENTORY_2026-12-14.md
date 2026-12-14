# TOD source inventory (2026-12-14)

Every published dataset behind the TOD tool numbers. Traced from the code on branch `tod-scripted-check`. Read-only: nothing was fetched or rebuilt.

Replaces the stale `docs/tod/TOD_DATA_SOURCES_IN_USE.md` (2026-12-04).

## Scope

- Wisconsin side: lot acres, statewide scale, placement, stop definitions.
- Study side: the 11 original places, study set 1 (2026-12-11).
- Tool lines covered: typical, strong, little.
- Post hoc places listed apart (Seattle Roosevelt, SF Balboa Park, SF Glen Park).

Out of scope (owned elsewhere or not counted):

- Shared all-housing baseline (baseline thread).
- District crosswalk `adu_model_district_crosswalk.csv` (shared with ADU).
- Broad-check cases: LA 2017, San Diego 2021, Honolulu 2017, Bellevue 2009, Chicago 2022.
- Old-method cost inputs (HUD, CBRE, IREM PDFs, ACS rents).
- Station-area enrich step (SLD, LODES, NRHP, ACS): central does not read it.

## How to read the table

- **Role C**: changes a counted number.
- **Role R**: read in a rebuild; counted numbers unchanged (checks, values, what-ifs).
- **One source per published dataset.** A series of vintages counts once (MapPLUTO archive, zoning snapshots, Statewide Parcel versions).
- **Shared**: used by more than one place, or by both sides.
- **Fetch script**: the script that downloads it today.

## Table 1. Shared sources (7)

| ID | Publisher | Dataset | What it gives | Used by | Role | Fetch script today |
|---|---|---|---|---|---|---|
| S1 | US DOT BTS | National Transit Map (stops, routes, agencies) | Rail and rapid stops; route types | Wisconsin; 9 places; post hoc | C | `fetch_tod_transit.py`, `fetch_tod_cases.py`, `fetch_tod_census_cases.py` |
| S2 | US Census Bureau | 2010 blocks with housing counts (TIGER2010BLKPOPHU) | 2010 homes; block outlines | PHL, Chicago, Saint Paul, Charlotte, Portland, Austin; SF | C | `fetch_tod_cases.py`, `fetch_tod_census_cases.py` |
| S3 | US Census Bureau | TIGER/Line 2020 blocks (ALAND20, housing) | Land acres fill; 2020 homes near stops | Wisconsin; Chicago, Denver, Seattle, SLC, Saint Paul | C | `fetch_tod_census_cases.py`, `fetch_legislative_districts.py` |
| S4 | US Census Bureau | Cartographic boundary files 2024 (cousub, county, place) | Wisconsin towns; Travis cut; city outlines | Wisconsin; Chicago, Austin; SF | C | `fetch_map_outlines.sh` (cousub, county); `build_parking_transit_share.py` (place) |
| S5 | US Census Bureau | Building Permits Survey, place files | Permit totals for checks | Places (diagnostics); SF check | R | `fetch_tod_control_cities.py` |
| S6 | US Census Bureau | TIGER/Line 2020 roads | Arterial tag on boundary edges | 11 places (little line) | C | `fetch_tod_causal_roads.py` |
| S7 | US Census Bureau | TIGER/Line 2024 area water | Water edges dropped from boundaries | 11 places (little line) | C | `fetch_tod_causal_roads.py`, `build_tod_net_coverage.py` |

Note: S2 and S3 are distinct Census products. Subtract 1 if counted as one.

## Table 2. Wisconsin side (25 sources; 10 if GTFS feeds count as 1)

| ID | Publisher | Dataset | What it gives | Role | Fetch script today |
|---|---|---|---|---|---|
| W1 | WI State Cartographer's Office | Statewide Parcels (V12; V9 2023 vintage) | Lot outlines and acres (V12); land values (V9, R) | C | `fetch_tod_parcels_zoning.py` (V12); `fetch_tod_land_values.py` (V9) |
| W2 | City of Madison | Tax parcels (OPEN_DATA2) | Madison lot outlines and acres | C | `fetch_samples.py` (`madison_parcels`) |
| W3 | City of Milwaukee | MPROP property file | Milwaukee homes, use, zoning code | R | `build_wi_baseline.py` (no manifest) |
| W4 | City of Milwaukee | Zoning layer | Zoning where MPROP lacks it | R | `fetch_tod_parcels_zoning.py` |
| W5 | City of Madison | Zoning layer | Zoning where parcels lack it | R | `fetch_tod_parcels_zoning.py` |
| W6 | City of Madison | TOD overlay boundary | Share of acres in overlay | R | `fetch_tod_parcels_zoning.py --only mad_tod` |
| W7 | City of Madison | Building permits | Floor area per home | R | `fetch_samples.py` |
| W8 | City of Madison | Zoning code text | Source for Madison rule table | R | `fetch_tod_parcels_zoning.py --only docs` |
| W9 | City of Milwaukee | Zoning code ch. 295 (Internet Archive copies, Legistar) | Source for Milwaukee rule table | R | `fetch_tod_parcels_zoning.py --only docs` |
| W10 | 16 transit agencies | GTFS feeds (list below) | 15- and 20-minute bus stops | C | `fetch_tod_transit.py` |

GTFS feeds, NTD id and agency (16):

- 50001 Valley Transit
- 50003 Kenosha
- 50004 La Crosse
- 50006 Racine
- 50008 MCTS (Mobility Database copy mdb-2127)
- 50009 Oshkosh
- 50088 Sheboygan
- 50091 Wausau
- 50096 Waukesha
- 50099 Eau Claire
- 50108 Janesville
- 50109 Beloit
- 50171 Fond du Lac
- 50359 Stevens Point
- 50442 La Crosse County
- 55312 The Hop

Wisconsin notes:

- Rapid stops: NTM route types plus 4 coded routes.
- Coded routes: The Hop, Kenosha streetcar, MCTS CN1, Madison A.
- Madison Metro GTFS not used (NTM route_desc instead).
- Placement: every lot within 1/4 mile, zoned or not.
- So zoning layers and rule tables are R.
- Zoning feeds the what-ifs (old-law placement) only.

## Table 3. The 11 places (53 sources)

| ID | Place | Publisher | Dataset | What it gives | Role | Fetch script today |
|---|---|---|---|---|---|---|
| N1 | New York | NYC DOB | Job filings, new buildings (ic3t-wcy2) | New homes, dates | C | `fetch_tod_cases.py` |
| N2 | New York | NYC DCP | MapPLUTO (02b to 18v1 archive) | Lots, acres, existing homes | C | `fetch_tod_cases.py` |
| N3 | New York | NYC DCP | Zoning map amendments (nyzma) | Rezoning outlines | C | `fetch_tod_cases.py` |
| N4 | New York | NYC DCP | Bloomberg-era rezonings | Adoption dates; treated lots (lot model) | C | `fetch_tod_cases.py` |
| N5 | New York | NYC DCP | Subway stations | Stops | C | `fetch_tod_cases.py` |
| P1 | Philadelphia | City L&I | New-construction permits (Carto) | New homes, dates | C | `fetch_tod_cases.py` |
| P2 | Philadelphia | City Planning | Remapping (district plans) | Rezoning outlines, dates | C | `fetch_tod_cases.py` |
| P3 | Philadelphia | City Planning | Base-district snapshots 2015 to 2025 | Before and after zoning (lot model) | C | `fetch_tod_cases.py` |
| P4 | Philadelphia | City Planning | Zoning code characteristics table | Height and FAR by district | C | `fetch_tod_cases.py` |
| P5 | Philadelphia | Water Department | Parcels (PWD) | Lots, acres | C | `fetch_tod_cases.py` |
| P6 | Philadelphia | OPA | Property points | Values join key | R | `fetch_tod_land_values.py` |
| P7 | Philadelphia | OPA | Assessments | Land values | R | `fetch_tod_land_values.py` |
| C1 | Chicago | Cook County Assessor | Parcel universe (nj4t-kc8j) | Lots, class codes | C | `station_cases/chicago.py --fetch`; `fetch_tod_radius_programs.py` |
| C2 | Chicago | Cook County Assessor | Residential characteristics (x54s-btds) | Year built, units | C | same |
| C3 | Chicago | Cook County Assessor | Condo characteristics (3r7i-mrz4) | Condo year built, units | C | same |
| C4 | Chicago | Cook County Assessor | Commercial valuation (csik-bsws) | Apartment year built, units | C | same |
| C5 | Chicago | Cook County Assessor | Assessed values (uzyt-m557) | Values | R | `fetch_tod_radius_programs.py` |
| C6 | Chicago | Cook County Assessor | Class definitions PDF (Lincoln Institute copy) | R1 not-homes codes (10) | C | **none** (see below) |
| C7 | Chicago | City of Chicago | Zoning, November 2012 (p8va-airx) | Before-reform zoning | C | `fetch_tod_cases.py` |
| C8 | Chicago | City of Chicago | Building permits (ydr8-5enu) | Check column only | R | `fetch_tod_cases.py` |
| K1 | Seattle (2) | King County Assessor | Data download (residential, apartment, condo, lookup) | Year built, units; R1 codes (7) | C | `fetch_tod_radius_programs.py` |
| K2 | Seattle (2) | King County GIS | Parcel address layer | Lot outlines | C | `fetch_tod_radius_programs.py` |
| K3 | Seattle (2) | City of Seattle | Current zoning detail | Reform outlines | C | `fetch_tod_cases.py` |
| K4 | Seattle (2) | City of Seattle | Zoned Development Capacity (2010, 2016) | Treated lots (lot model) | C | `fetch_tod_cases.py` |
| K5 | Seattle (2) | Seattle SDCI | Building permits (76t5-zqzr) | Permit years | C | `fetch_tod_cases.py` |
| K6 | Seattle (2) | City of Bellevue | Permits | Read with King permit years | R | `fetch_tod_cases.py` (adapter) |
| SP1 | Saint Paul | City of Saint Paul | Tax parcels | Lots, year built | C | `fetch_tod_cases.py`; `fetch_tod_radius_programs.py` |
| SP2 | Saint Paul | City of Saint Paul | Zoning over time (2010, 2011, 2012, 2017) | Treated lots (lot model) | C | `fetch_tod_cases.py` |
| SP3 | Saint Paul | City of Saint Paul | Housing Production (Q3 2024) | Loaded, not counted | R | `fetch_tod_cases.py` |
| CH1 | Charlotte | Mecklenburg County (City Hub) | Building permit locations | New homes, dates | C | `fetch_tod_cases.py` |
| CH2 | Charlotte | NC OneMap | Statewide parcels (Mecklenburg) | Lots, acres | C | `fetch_tod_radius_programs.py` |
| CH3 | Charlotte | City of Charlotte | Rezoning history | Treated lots (lot model) | C | `fetch_tod_cases.py` |
| CH4 | Charlotte | City of Charlotte | Pre-UDO zoning | Before-reform zoning | C | `fetch_tod_cases.py` |
| CH5 | Charlotte | City of Charlotte | All parcel data | Lot-model lots | C | `fetch_tod_cases.py` |
| CH6 | Charlotte | City of Charlotte | Council districts | City outline | C | `fetch_tod_cases.py` |
| D1 | Denver | Denver Open Data | Parcels (citywide) | Lots, D_CLASS; R1 codes (10); R4 | C | `fetch_tod_radius_programs.py` |
| D2 | Denver | Denver Open Data | Residential permits (layer 316) | New homes, dates | C | `fetch_tod_new_cities.py` |
| D3 | Denver | Denver Open Data | Commercial permits (layer 317) | New homes, dates | C | `fetch_tod_new_cities.py` |
| D4 | Denver | Denver Open Data | Zone map amendments | Reform outlines | C | `fetch_tod_new_cities.py` |
| D5 | Denver | Denver Open Data | Rail stations | Stops | C | `fetch_tod_new_cities.py` |
| PO1 | Portland | PortlandMaps (Metro RLIS) | Taxlots | Lots, PROP_CODE; R1 codes (7); R4 | C | `fetch_tod_radius_programs.py` |
| PO2 | Portland | PortlandMaps BDS | Permits (residential, commercial) | New homes, dates | C | `fetch_tod_new_cities.py` |
| PO3 | Portland | City of Portland BHD | Zone changes | Reform outlines | C | `fetch_tod_new_cities.py` |
| PO4 | Portland | TriMet / City | MAX stops | Stops | C | `fetch_tod_new_cities.py` |
| PO5 | Portland | TriMet / City | Streetcar stops | Stops | C | `fetch_tod_new_cities.py` |
| A1 | Austin | City of Austin | Land Use Inventory Detailed 2025 (7vsm-dvxg) | Lots, year built (study set 1) | C | `station_cases/cluster_west.py --fetch-austin-landuse` |
| A2 | Austin | Travis Central Appraisal District | Parcels | Lots (current tool file) | C | `fetch_tod_radius_programs.py` |
| A3 | Austin | City of Austin | Issued permits (3syk-w9eu) | New homes, dates | C | `fetch_tod_new_cities.py` |
| A4 | Austin | City of Austin | MetroRail stations | Stops | C | `fetch_tod_new_cities.py` |
| A5 | Austin | City of Austin | 2009 regulating plans map | Reform outlines | C | `fetch_tod_case_documents.py` (re-fetch and check) |
| SL1 | Salt Lake City | UGRC | Land Information Records parcels (county) | Lots, acres | C | `fetch_tod_radius_programs.py` |
| SL2 | Salt Lake City | UGRC / WFRC | Housing Unit Inventory | New homes, year built | C | `fetch_tod_new_cities.py` |
| SL3 | Salt Lake City | Jacobs (ArcGIS Online) | SLC zoning 2020 snapshot | Reform outlines | C | `fetch_tod_slc.py` |

Place notes:

- Austin: A1 and A2 both listed.
- Tool's 10,028 homes uses A2 (old file).
- Study set 1 (10,230 homes) uses A1.
- A2 is gated off in new builds.
- Saint Paul: Met Council swap not wired.
- Saint Paul table still says "Saint Paul parcels year built".
- Met Council parcel points fetched, read nowhere.
- Met Council permits: no fetch script.
- Chicago: permits are a check column only.
- Seattle K6: effect on Seattle values unchecked.
- Mecklenburg and SLC: no R1 code list.

## Table 4. Post hoc additions (5 new sources)

| ID | Place | Publisher | Dataset | What it gives | Fetch script today |
|---|---|---|---|---|---|
| SF1 | SF (2) | DataSF | Parcels (acdm-wktn) | Lots, acres | `station_cases/cluster_sf.py --fetch` |
| SF2 | SF (2) | DataSF (DBI) | Building permits (i98e-djp9) | New homes, dates | same |
| SF3 | SF (2) | DataSF (Assessor) | Secured roll (wv5m-vpq2) | Year built, units | same; `run_tod_sf_candidates_check.py` |
| SF4 | SF (2) | DataSF | Zoning snapshots (8 vintages) | Before and after zoning | same |
| SF5 | SF (2) | DataSF | Height and bulk snapshots (5 vintages) | Before and after height | same |

Post hoc notes:

- SF also uses S1, S2, S4, S5.
- Seattle Roosevelt: no new source.
- Roosevelt uses K1 to K5, S1, S3.

## Table 5. Team-made committed files (flagged; not counted as sources)

| File | Made how | Feeds | Re-creatable by script? |
|---|---|---|---|
| `reference/tod_r1_not_homes_codes.csv` | Coded by the team from cited dictionaries | Big-lot rule R1 (C) | No |
| `reference/tod_hand_check_corrections.csv` | NYC 3,828 rows, PHL 144 rows scripted | NYC and PHL rule rows (C) | Yes, `build_tod_hand_check_rules.py` |
| same file, other places | AI-helper rows | Nothing counted (rules R1 to R4 replace) | Not used |
| `reference/tod_zoning_rules_milwaukee.csv` | Coded by the team from W9 | What-ifs (R) | No |
| `reference/tod_zoning_rules_madison.csv` | Coded by the team from W8 | What-ifs (R) | No |
| `reference/tod_austin_dayone_regulating_plans.geojson` | Copy of A5 | Austin reform outline (C) | Yes, checked 566 of 566 features match (2026-12-04) |
| `reference/rehosted/tod_charlotte/` | Derived copy of Charlotte tables (CC BY-NC-SA) | Fallback only; identical to live | Yes, from CH1 to CH6 |

## Stale rows in the 2026-12-04 doc

- "Our hand check": replaced by rules R1 to R4.
- Madison zoning in section 1: R now, not C.
- Austin "County parcels": now A1 in study set 1.
- Saint Paul "City housing production": R only.
- Portland "Regional tax lots": PortlandMaps taxlots (RLIS).
- Charlotte lots: NC OneMap parcels.
- Madison GTFS: replaced by NTM route_desc.

## Totals

| Group | Sources (count) |
|---|---|
| Shared | 7 |
| Wisconsin side only | 25 (10 if 16 GTFS feeds count as 1) |
| 11 places only | 53 |
| All, without post hoc | 85 (70 with GTFS as 1) |
| Post hoc additions | 5 |
| All, with post hoc | 90 (75 with GTFS as 1) |

Counts by role, without post hoc (85):

- Role C: 71 of 85 sources (16 are GTFS feeds).
- Role R: 14 of 85 sources.
- R list: S5, W3 to W9, P6, P7, C5, C8, K6, SP3.

Fetch status, with post hoc (90 sources):

- Fetched by a script today: 89 of 90.
- Not fetched by any script: 1 of 90.
- That one: C6, Cook Assessor class definitions PDF.
- Assessor site refuses scripts (HTTP 403).
- Lincoln Institute copy read; not on disk.
- Its 10 codes sit in the R1 file.

Fetched, but with caveats:

- W3 MPROP: no manifest; baseline script fetches.
- S4 place file: logged in `_downloads.json` only.
- S3: some copies linked from other folders.
- A5: committed copy; script re-fetches and checks.
- Out of scope: CBRE and IREM PDFs downloaded manually.
