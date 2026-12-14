# TOD statewide land scale on the same lot method (plan, 2026-12-14)

Locked before computing. This file is committed alone, before any new number exists.
Owner decision: Ryan, 2026-12-14 (decision card).

## Why

The TOD central is `e × A / 100 × 5 × s`:

| Term | Value now | Unit | Built by |
|---|---:|---|---|
| e | 34.2136 | extra homes per 100 lot acres a year | study-set run, set 1 |
| A | 4,874.1 | lot acres within ¼ mile, Milwaukee + Madison cities | `scripts/build_tod_station_wisconsin.py` (wi_lots_station) |
| s | 1.2269 | ratio, all Wisconsin ÷ the two cities | `scripts/build_tod_station_areas.py` (tod_station_areas.csv) |

- s = 6,394.4 ÷ 5,211.6 acres. Both come from a **different** lot method than A.
- That method gives the two cities more land than A does:

| City | Acres, station-areas method | Lots | Acres, wi_lots_station (A) | Lots |
|---|---:|---:|---:|---:|
| Madison | 3,647.5 | 6,262 | 3,462.9 | 5,963 |
| Milwaukee | 1,564.1 | 3,739 | 1,411.2 | 3,249 |

- So s mixes two methods. The fix: build s with A's own method.

## 1. The lot method (the wi_lots_station way)

**Lots**
- One lot = one parcel outline. Stacked condominium outlines (identical outlines, compared as exact coordinates) are one lot.
- Lot point: the outline's representative point (GEOS interior point), as wi_lots_station.
- Lot acres: planar outline area in EPSG:3071 ÷ 4,046.856 m² per acre. Same as A's `acres` column.
  - In A, `acres_land` equals `acres` for both cities (sums identical). The new table uses outline acres.
- Every outline counts: public, exempt, vacant, parks, any use. A counts public land the same way.
- Outlines with no geometry are dropped (as A).

**Parcel sources**

| Place | Parcel source | Same as A? |
|---|---|---|
| City of Milwaukee | V12 `v12_milwaukee.geojson`, PLACENAME = CITY OF MILWAUKEE | Yes, A's own loader |
| City of Madison | City tax parcels `madison_parcels/tax_parcels.geojson` | Yes, A's own loader |
| Every other place | V12 county files `data/raw/tod_capacity/v12_*.geojson`, minus the two cities | Same files the station-areas builder uses for suburbs |

- The two cities' lots are rebuilt by calling A's loaders (`milwaukee_lots`, `madison_lots`) unchanged.
- Suburb lots: same outline grouping, point and acres code as A's loaders.
- Place name: V12 PLACENAME, written as the station-areas builder writes it (e.g. "Wauwatosa city").
- Duplicate check: a suburb lot whose point is within 1 m of a city lot's point is dropped as a duplicate. Count reported.
- Nothing new is fetched. All files are already on disk.

**Distance and band**
- Distance: lot point to the nearest station point, metres, EPSG:3071.
- Band edge: within ¼ mile = distance ≤ 402 m (A's `QUARTER = 402.0`, band `0-1/4`).

## 2. The stops

- Stops: `reference/tod_stops.csv`, `flag_a_rapid == 1`. 266 stops statewide:

| Agency | Stops |
|---|---:|
| City of Madison | 138 |
| Milwaukee County | 77 |
| City of Milwaukee | 29 |
| City of Kenosha | 22 |

- Stations: platforms merged as A does (`merge_stops`, 75 m buffers).
- Two station sets, so A stays exactly as built:
  1. **In-city stations:** stops inside Milwaukee or Madison city, merged together. Exactly A's stations.
  2. **Outside stations:** all other qualifying stops, merged together the same way.
- Each lot's distance = to the nearest station of either set.

## 3. The places

- Every Wisconsin place with lot land within 402 m of a station.
- Expected (from the station-areas table): Milwaukee city, Madison city, Wauwatosa city, Kenosha city, Shorewood Hills village, Sun Prairie city, Burke town, Blooming Grove town.
- Any other place that turns up is kept and listed. Lots with no PLACENAME are listed as "(unknown)".

## 4. The formula for s

- **A (denominator):** Milwaukee + Madison city lots within 402 m of an **in-city** station. Must equal 4,874.1 acres (check; the run stops if it differs by more than 0.1 acre).
- **Numerator, three parts (acres):**
  1. A;
  2. Milwaukee + Madison city lots within 402 m of an outside station only (not within 402 m of an in-city station);
  3. Lots in every other place within 402 m of any station.
- **s_new = (part 1 + part 2 + part 3) ÷ A.**
- Stored to 4 decimals, like s now.

## 5. What changes

**Outputs that scale by s_new ÷ s_old** (s_old = 1.2269, the value stored and used now)

| Output | Now | Where |
|---|---:|---|
| Central | 10,230 | headline, set 1 |
| Range (fake stops) | 3,830 to 16,745 | headline, set 1 |
| Leave one place out | 7,545 to 12,232 | headline, set 1 |
| Upper line (15% district) | 12,714 (9,004 to 16,985) | study_run scaled lines |
| What-if: district 10% | 8,476 | study_run |
| What-if: district 25% | 21,190 | study_run |
| Check: straight line at 15% | 8,353 | study_run |
| What-if: option D lower (lot model) | 824 | `tod_optiond_line.csv` |
| What-ifs: 2×2 (13,451), trend-adjusted 2×2 (5,624), line-age matched (6,932), transit alone (5,315) | as listed | `tod_causal_lines.csv` |
| How sure: fake-stops range | same as range | bundle |
| How sure: hold-out rows and typical miss | 12,698 miss | `tod_holdout_check_2026-12-14.json` (set 1) |
| Every by-year, by-place, by-county and by-district split of the above | — | `run_tod_model.py` outputs |

- Counts that do not scale: e (34.2136), fake sets (35 of 10,000), hold-out places inside their range (7 of 10).

**Decision 1 (recommend: scale it).** The lower line (edge test, 3,958; 90% 2,280 to 5,791) is also `× 15% × A / 100 × 5 × s`.
- Recommend scaling it too. Otherwise the lines sit on two land scales.
- If you say no, it stays at 3,958 and its label says it uses the old scale.

**How the scale reaches the outputs**
- New script `scripts/build_tod_statewide_land_scale.py` writes:
  - `data/processed/tod_station_area/wi_lots_statewide_quarter.parquet` (new name; lot rows; git-ignored; no owner names or addresses);
  - `reference/tod_statewide_land_scale.csv` (place rows: place, county, lots, acres, part 1/2/3; plus totals and s). No parcel ids.
- `scripts/build_tod_optiond_line.py`: `statewide_scale()` reads the new file instead of `tod_station_areas.csv`.
  - First a check: rerun with the old scale must reproduce the committed `tod_optiond_line.csv`. If not, I stop and report.
- `scripts/build_tod_causal_lines.py`: rerun. It reads the scale from `tod_optiond_line.csv`. Same reproduce check first.
- `missing_middleware/tod/study_run.py`: the headline's Wisconsin numbers (central, range, leave one out) × s_new ÷ s_old, where s_old is the scale the run used (1.2269, recorded in the run's factor). The factor becomes A / 100 × 5 × s_new.
- Hold-out rows: scaled by the same ratio in the bundle builder, rounded to whole homes. The committed JSON is not edited.

## 6. Placement across places

- **Now:** each place's share of the state's homes = its share of ¼-mile lot acres from `data/processed/tod_model/lots.parquet` (`run_tod_model.quarter_mile_acres`).
  - That layer is built with the station-areas loaders: the **old** method, the same land as `tod_station_areas.csv`.
- The bundle also **shows** station-areas acres: each place's `quarter_acres`, and the pilot corridors' acres and district acres (15%).

**Decision 2 (recommend: switch).** Switch placement to the new lot table.
- Each place's weight = its acres in `reference/tod_statewide_land_scale.csv` (parts 1 + 2 + 3 for the two cities; part 3 for the rest).
- Then the weights add up to s_new × A: the same land as the scale.
- The shown acres (place `quarter_acres`, corridor acres, district acres) switch to the same table.
- Corridor existing homes stay from `tod_station_areas.csv`. Homes are not part of this fix; the note says so.
- If you say no: placement stays on the old layer. Totals still scale; only the split between places keeps the old method.

## 7. Nothing else changes

- e, the 11 places, their effects, lot shares, fake draws: unchanged.
- The shared all-housing baseline and the near-stop baseline: unchanged.
- Earlier lines that are shares of stock (Auckland, Los Angeles TOC, Stacy): unchanged; they do not use s.
- Stop definitions, bands beyond ¼ mile, timing (11-place build-up): unchanged.
- `reference/tod_station_areas.csv` and its builder: not rebuilt, not edited.
- No team-coded zoning table (`reference/tod_zoning_rules_*.csv`) is opened.
- Research scripts with 1.2269 written in (fake stops, causal predict, edge, line-age): not rerun; their committed outputs stay as dated records.
- No existing file under `data/` is overwritten.
- Docs: a dated note in `docs/tod/MODEL_AND_ASSUMPTIONS_TOD.md` and a results section here. Other doc numbers are left to the doc thread.

## 8. Checks before the PR

- A from the new table = 4,874.1 acres (±0.1).
- Parts 1 + 2 + 3 = statewide total; s_new = total ÷ A.
- Placement weights sum to the statewide total (if Decision 2 is yes).
- Statewide sum of by-place additions = statewide line (each scenario).
- Python tests, UI type check, UI build, Playwright.

## Audit additions (2026-12-14, before computing)

**Owner answers**
- Decision 1: **yes.** The lower line scales. Its data label stays "3,958 (2026-12-07 data)", plus "land scale updated 2026-12-14".
- Decision 2: **yes.** Placement and the shown acres switch to the new table. A note keeps saying corridor existing homes come from the old table.

**1. Keep the two causes apart**
- The old s did **not** use merged stations. `build_tod_station_areas.py` measures each lot to the nearest **raw** stop (all 266 `flag_a_rapid` stops, no 75 m merge). City lots were measured against every stop, in or outside the city.
- So two things differ: the lot method and the stop set.
- I also report s with the new lot method on the **old stop set**:
  - every lot measured to the nearest raw stop of all 266;
  - s_oldstops = all lots within 402 m ÷ the two cities' lots within 402 m.
- Comparison table: old s, s_oldstops (lot method only), s_new (lot method + stations).

**2. Sources and code**
- V12 county files (`v12_milwaukee`, `v12_dane`, `v12_kenosha`, `v12_waukesha`, `v12_ozaukee`, `v12_eau_claire`): fetched by `scripts/fetch_tod_parcels_zoning.py` (`fetch_v12`). Manifest: `data/raw/tod_capacity/manifest.json`, accessed 2026-10-26; parcels within 0.6 mile of stops.
- Geometry: the repo's own `missing_middleware/geom.py` and `missing_middleware/geom_extra_station.py` only.
  - The interior point is `geom_extra_station.interior_points`: a numpy port of the GEOS rule. No shapely, no GEOS library.
  - Dependencies used: numpy, pandas, scipy, pyarrow. All already in `pyproject.toml`. None added.

**3. Stop before scaling**
- After the land run, I send: s_new; parts 1–3 by place; the duplicate count; any "(unknown)" place lots.
- No scaled output is built until the coordinator says go.

## Results (2026-12-14, after the audit's go)

**The scale**
- A rebuilt: 4,874.093 acres (matches).
- Statewide: 6,019.573 lot acres within 402 m of a rail or rapid station, 11,716 lots.
- **s_new = 6,019.573 ÷ 4,874.093 = 1.2350** (was 1.2269). Ratio 1.0066.
- Duplicates dropped: 0.

**Acres by place** (lot acres within 402 m; part 1 = A, part 2 = city lots near outside stations only, part 3 = other places)

| Place | Lots | Part 1 | Part 2 | Part 3 | Total |
|---|---:|---:|---:|---:|---:|
| Madison city | 5,964 | 3,462.9 | 12.4 | 0 | 3,475.3 |
| Milwaukee city | 3,557 | 1,411.2 | 59.0 | 0 | 1,470.2 |
| Wauwatosa city | 1,233 | 0 | 0 | 526.4 | 526.4 |
| Kenosha city | 549 | 0 | 0 | 246.6 | 246.6 |
| Shorewood Hills village | 302 | 0 | 0 | 159.1 | 159.1 |
| Sun Prairie city | 84 | 0 | 0 | 92.3 | 92.3 |
| Burke town | 11 | 0 | 0 | 46.6 | 46.6 |
| Blooming Grove town | 14 | 0 | 0 | 2.1 | 2.1 |
| (unknown), Kenosha County | 2 | 0 | 0 | 0.9 | 0.9 |
| **Wisconsin** | **11,716** | **4,874.1** | **71.4** | **1,074.1** | **6,019.6** |

**Two causes apart** (audit addition 1)

| Version | State acres | Two cities | s |
|---|---:|---:|---:|
| Old: station-areas lots, raw stops | 6,394.4 | 5,211.6 | 1.2269 |
| New lots, old stop set (266 raw stops) | 6,391.8 | 5,209.5 | 1.2270 |
| New lots, merged stations (this fix) | 6,019.6 | 4,874.1 | 1.2350 |

- The lot method alone moves s by 0.0001. The 75 m station merge causes the change.
- Stations after the merge: 104 (Madison 53, Milwaukee 31, Wauwatosa 11, Kenosha 5, Shorewood Hills 3, Sun Prairie 1), from 266 stops.

**Lines** (extra homes near stops, Wisconsin, Years 1–5)

| Line | Old | New |
|---|---:|---:|
| Central | 10,230 | 10,298 (10,297.5) |
| Range (fake stops) | 3,830 to 16,745 | 3,855 to 16,855 |
| Leave one place out | 7,545 to 12,232 | 7,595 to 12,313 |
| Upper (15% district) | 12,714 (9,004 to 16,985) | 12,798 (9,063 to 17,097) |
| Lower (edge test, 2026-12-07 data) | 3,958 (2,280 to 5,791) | 3,984 (2,295 to 5,829) |
| District 10% / 25% | 8,476 / 21,190 | 8,532 / 21,330 |

**Placement** (central, share of the state's extra homes)

| Place | Old share | New share |
|---|---:|---:|
| Madison city | 57.1% | 57.7% |
| Milwaukee city | 24.5% | 24.4% |
| Wauwatosa city | 9.6% | 8.7% |
| Kenosha city | 4.1% | 4.1% |
| Shorewood Hills village | 2.5% | 2.6% |
| Sun Prairie city | 1.5% | 1.5% |
| Burke town | 0.7% | 0.8% |

**One knock-on**
- The upper line's busiest Madison-metro year (2029) is now 25.84 apartment homes permitted per 1,000 homes. The highest peer-metro year is 25.74. Before, it was 25.57.
- The How sure note said "No scenario reaches it" as fixed text. It now names the line that passes, from the data.

## Stop layer fix (plan, 2026-12-14, committed before building)

Owner ruling (Ryan, 2026-12-14 21:10 UTC): "we should be basing it on stops in WI jurisdictions." Built on branch `tod-wi-stop-layer`, its own PR stacked on the land-scale PR.

**Findings that shape the fix (from data on disk)**

| Question | Answer |
|---|---|
| Which NTM stops does the WI layer read now? | `data/raw/tod_transit/ntm/stops.json`: only the 27 agencies whose home state is WI (`fetch_tod_transit.py`, `State='WI'`) |
| Non-WI agencies' stops on disk inside Wisconsin | One: Metra (NTM 50118) "Kenosha", in `data/raw/tod_census_cases/ntm_rail_stops.json` (rail stops of 13 states' agencies; `stop_type` 2, Rail) |
| Amtrak stops on disk | None. Amtrak's home state is not in either fetch. A "with Amtrak" run needs a new NTM fetch |
| Flagged stops not served by the rapid route | MCTS: 77 flagged, 33 served by CN1 trips in MCTS GTFS (44 not). Kenosha: 22 flagged, 17 on the streetcar (5 not). Hop: 29 flagged, 26 in Hop GTFS (3 not) |
| Madison | No Madison GTFS on disk (AQ-045 uses NTM route descriptions). Cannot tell which of the 138 flagged stops Route A serves |

**Method**
1. **Stops in Wisconsin, any agency.** Boarding stops whose point lies inside Wisconsin's county subdivisions (Census 2024, on disk), from every NTM stop file on disk, whatever the agency's home state.
   - Rail and rapid judged as now (`transit.is_rapid`: NTM rail route types, The Hop, CN1, SC, Route A).
   - A stop with no route line on disk (Metra Kenosha) is rail when its NTM `stop_type` is rail (2).
   - Amtrak stays excluded (`EXCLUDED_AGENCY_PATTERN`; no intercity rail in the training places).
2. **Served-by rule.** Where the agency's GTFS is on disk (MCTS, Kenosha, The Hop), a stop keeps its rapid flag only if trips of the rapid route stop there. Madison is unchanged.
3. **Rebuild:**
   - `scripts/build_tod_stops.py`, which writes `tod_stops.csv`, the near-stop homes and the definition summary. Its rerun on the old rule reproduces the committed files exactly (checked).
   - Then `build_tod_statewide_land_scale.py`, with new output names: A and the state acres on the new stops.
   - The option D line takes A from that table (`acres_part1`; equal to the versions file today, 4,874.093).
   - Then `run_tod_model.py` and both bundles.
4. **Not rebuilt:** `wi_lots_station.parquet` and what reads it (the option D lower, a lot model what-if); it keeps the old stops, and its label says so.

**Sensitivities (report only, not in the tool)**
- With Amtrak: needs a fetch. I ask first.
- Rail only: (a) The Hop + Kenosha streetcar; (b) (a) + Metra Kenosha. Formula: central = 34.2136 × rail acres ÷ 100 × 5; range = each run range end × rail acres ÷ 100 × 5 ÷ 299.0 (the run's factor).

**Flag for the owner:** Madison's 138 flagged stops (57 stations) against about 30 to 35 Route A stations. The size cannot be told from data on disk.

### Changes to this plan after it was locked (coordinator, 2026-12-14)

- **The served-by rule (method step 2) is not applied.** It rests on agency GTFS, and Madison's can't be checked
  (its GTFS is barred, AQ-045). It stays a proposal for the owner, to be weighed with the strict rapid-bus standard
  (`docs/tod/RAPID_BUS_STANDARD_PLAN_2026-12-14.md`). Its estimated effect (not in the tool):

  | Version | Stations | A (acres) | State (acres) | s | Central (homes) |
  |---|---:|---:|---:|---:|---:|
  | Location layer (built) | 104 | 4,874.1 | 6,022.2 | 1.2356 | 10,302 |
  | Plus served-by rule (MCTS, Kenosha, Hop; Madison unchanged) | 95 | 4,722.7 | 5,852.9 | 1.2393 | 10,012 |

- **Stops by location come from the NTM itself** (owner, 21:33 UTC: "use the national transit data for identifying
  stops geographically located in WI"). `fetch_tod_transit.py --only ntm_wi_location` queries the NTM stops layer by
  the Wisconsin bounding box. It keeps the stops of agencies outside the WI agency table, those agencies' rows and
  their route shapes. These are new files with their own manifest (`data/raw/tod_transit/manifest_wi_location.json`).
  The stop builder clips them to the Census county subdivisions (within 100 m). The rail and rapid rule is unchanged.
  So Metra Kenosha comes from this layer, not from the study-place rail file.
- **Amtrak:** Amtrak's stations are not in the NTM stops layer; the NTAD has a separate Amtrak Stations layer, which
  is not fetched. So "with Amtrak" is **not computed**. Intercity rail is not in the training places, and a download
  needs the owner's explicit OK.

### Results (stop layer by location, built)

- The box query found 3,441 stops of 16 agencies outside WI's agency table. Only 2 of those agencies have stops
  inside Wisconsin:
  - Duluth Transit Authority: 156 bus stops in Superior, none of them rail or rapid;
  - Metra (NTM 50118): the Kenosha station, which is rail.
- 23 stops of WI agencies lie outside Wisconsin and drop out. None is rail or rapid (La Crosse MTU 16 in Minnesota;
  Beloit 1 and Sheboygan 1). Other agencies' stops outside Wisconsin also drop out, such as Metra Antioch and Winthrop Harbor in Illinois.
- Rail and rapid stops: 266 → 267 (Metra Kenosha). Stations after the 75 m merge: 104 → 104, because Metra joins a
  streetcar station 74 m away.

| Measure | Before (land-scale PR) | After (location layer) |
|---|---:|---:|
| Stations | 104 | 104 |
| A, the two coded cities (acres) | 4,874.1 | 4,874.1 |
| Statewide ¼-mile lot acres | 6,019.6 | 6,022.2 |
| Kenosha city acres | 246.6 | 249.2 |
| s | 1.2350 | 1.2356 |
| Central, 2027–2031 (homes) | 10,298 | 10,302 |
| Range (fake-law) | 3,855–16,855 | 3,857–16,863 |
| Leave one place out | 7,595–12,313 | 7,598–12,319 |
| Lower line | 3,984 | 3,986 |
| Upper line | 12,798 | 12,804 |
| Rail only: Hop + Kenosha streetcar (sensitivity) | 1,313 | 1,313 |
| Rail only: plus Metra (sensitivity) | 1,318 | 1,318 |
| Rail only: plus Amtrak | not computed | not computed |

- Homes near stops (main definition): 313,303 → 313,627 (Kenosha city 3,776 → 3,839).
- The "today" page groups Metra with Kenosha ("Kenosha (streetcar and Metra)").
