# TOD method details (2026-12-14)

- **Status:** research only. No counted number, tool file or bundle changes.
- **Counted run:** [STUDY_SET_RUN_2026-12-11.md](STUDY_SET_RUN_2026-12-11.md), driver `scripts/run_tod_study_set_2026_12_11.py`.
- **Units:**
  - "per 100 ac" = extra homes permitted per 100 lot acres a year, ¼-mile band.
  - "WI homes" = extra homes near stops, Wisconsin, Years 1–5 = per 100 ac × 299.00.
- **Locked methods:**
  - The item 5 and item 7 methods were committed alone in 0d80c42e (2026-12-14, 18:05:51 UTC), before computing.
  - They are kept word for word in "Locked methods" at the end.
- **Diagnostic scripts in the repo** (change no tool number):
  - `scripts/report_tod_census_permit_check.py` rebuilds `reference/tod_census_permit_check_2026-12-14.csv` (section 1).
  - `scripts/report_tod_acres_fill.py` rebuilds `reference/tod_acres_fill_2026-12-14.csv` (section 3).
- **Scratch scripts** (not tool code, not in the repo), in the session scratchpad:
  - `m4/counts.py`
  - `m5/lopo.py`
  - `m7/small_records.py`
- **New reference files** (none holds ids, owners or addresses):
  - `reference/tod_census_permit_check_2026-12-14.csv`
  - `reference/tod_acres_fill_2026-12-14.csv`
  - `reference/tod_study_set_counts_2026-12-14.csv`
  - `reference/tod_prediction_check_2026-12-14.csv`, `reference/tod_holdout_fake_range_2026-12-14.csv`, `reference/tod_holdout_check_2026-12-14.json`
  - `reference/tod_r1_r4_every_size_2026-12-14.csv`
  - `reference/tod_r1_r4_small_records_2026-12-14.csv`

## 1. Census permit check

**What it is**
- It compares the city source's new homes with the Census Building Permits Survey (BPS), by window.
- **Unit:** homes (housing units), summed over the window's years.
- **Ratio:** source homes ÷ BPS units. 1.00 means they agree.
- **Scope:** the whole city (Charlotte: the whole county), not just the lots near stops.
- **It is a diagnostic only.** It changes no data.
  - `cluster_north.census_check()` sits under "checks (not used by the builder)".
  - The `cluster_west.build()` diagnostics are printed only. Nothing is written.
  - `run_tod_sf_candidates_check.permit_coverage()` and `chicago.checks()` only print or return tables.
- **No threshold.** No code flags, drops or rescales a place for its ratio.
- **When a ratio was off:** a cleaning rule was added by hand, and the ratio was printed again. These are the "fit-and-fix" rules. Examples:
  - Charlotte: staged permits deduplicated (0.95 and 1.24 became 0.88 and 0.95).
  - New York: "1-2-3 family" jobs capped at 3 homes; refiled jobs counted once.
  - Saint Paul: hotel and nursing-home units dropped (3,668).
- **The only pass band anywhere** is the Roosevelt unit check: ±25%, a convention. That compares the lot table with SDCI permits, not with BPS.
- **New York, Philadelphia:** no check exists for the station-area path.
  - `run_tod_cases.permit_file_checks()` checks the older case-study files only, by year (Brooklyn, Philadelphia County, Chicago).
  - So this check was reproduced by `scripts/report_tod_census_permit_check.py`, from the counted permit loaders (`nyc_phl.nyc_permits_bbl()`, `nyc_phl.city_permits("phl")`).
- **Denver, Portland, Austin, Salt Lake City:** the check lives inside `build()`. Its arithmetic was reproduced without rebuilding the lot tables (`log new_<window>_all` against `bps()`).
- **Chicago:** `chicago.checks()` part (b) was reproduced for the counted windows. A comparison-suburb row was added; it is new and is not in the code.

**Reform and comparison sides**
- BPS has no locations, so the check cannot split reform from comparison.
- Where both sides are in one city file, one ratio covers both sides. That holds for New York, Philadelphia, Denver, Portland, Austin, Salt Lake City, Saint Paul, Charlotte and San Francisco.
- So a city-wide over-count or under-count falls on both sides. It does not show whether one side is counted better than the other.
- **Seattle:** the comparison also has 74 out-of-city lots (SeaTac 32, Tukwila 42) of 1,589 within ¼ mile. They are not checked.
- **Chicago:** every comparison lot is in the suburbs. The code checks Chicago city only. The new suburb row is below.

**Set 1 results (source homes, BPS units, ratio; whole window)**

| Place | Before years | Source homes | BPS units | Ratio | After years | Source homes | BPS units | Ratio |
|---|---|---:|---:|---:|---|---:|---:|---:|
| Seattle Othello | 2006–2011 | 27,932 | 24,233 | 1.15 | 2013–2017 | 48,286 | 45,348 | 1.06 |
| Seattle Mount Baker | 2008–2013 | 25,505 | 25,473 | 1.00 | 2015–2019 | 51,284 | 49,928 | 1.03 |
| Saint Paul | 2010 (1 year) | 66 | 22 | 3.00 | 2012–2016 | 2,157 | 3,191 | 0.68 |
| Charlotte (county) | 2013–2018 | 54,439 | 61,978 | 0.88 | 2020–2024 | 61,624 | 64,953 | 0.95 |
| Chicago city (counted source) | 2009–2014 | 26,328 | 16,505 | 1.60 | 2016–2020 | 34,379 | 36,539 | 0.94 |
| Chicago comparison suburbs (new row) | 2009–2014 | 3,969 | 2,603 | 1.53 | 2016–2020 | 4,876 | 4,055 | 1.20 |
| Denver | 2013–2017 | 34,945 | 38,096 | 0.92 | 2019–2023 | 31,117 | 36,410 | 0.85 |
| Portland | 2014–2019 | 31,651 | 31,887 | 0.99 | 2021–2025 | 16,005 | 11,237 | 1.42 |
| Salt Lake City | 2004–2009 | 3,593 | 2,872 | 1.25 | 2011–2015 | 4,124 | 2,284 | 1.81 |
| Austin (with coordinates, Travis part) | 2003–2008 | 36,326 | 41,548 | 0.87 | 2010–2014 | 28,986 | 38,438 | 0.75 |
| Austin (all cleaned permits) | 2003–2008 | 46,358 | 41,548 | 1.12 | 2010–2014 | 40,622 | 38,438 | 1.06 |

**New York and Philadelphia: ratio across rezonings (each rezoning has its own window)**

| City | Rezonings | Before ratio, min–median–max | After ratio, min–median–max |
|---|---:|---|---|
| New York (5 boroughs) | 23 | 0.98 – 1.09 – 1.36 | 0.98 – 1.14 – 1.52 |
| Philadelphia | 83 | 1.00 – 1.11 – 1.21 | 1.04 – 1.15 – 1.46 |

- **New York's highest after ratios** are 1.39 to 1.52, in the windows 2008–2012, 2009–2013 and 2010–2014.
  - Jobs are dated by "fully permitted" year, which trails the first permit. BPS fell in 2009–2010.
  - Earlier finding (CASE_RESULTS): Brooklyn 2009 was +234%.
- **Philadelphia's highest after ratios** are 1.41 to 1.46, in the windows 2015–2019 and 2016–2020.
  - The permit system changed in 2019–2020.
  - Earlier finding (CASE_RESULTS): +24% to +78% a year in 2016–2020.
- **Older doc values** (STATION_AREA_PLAN): "New York 1.00–1.19 by window; Philadelphia 1.03–1.26". No code for them was found. Today's reproduction is wider.

**Set 3's added cases**

| Case | Before years | Source homes | BPS units | Ratio | After years | Source homes | BPS units | Ratio |
|---|---|---:|---:|---:|---|---:|---:|---:|
| Seattle Roosevelt (same city source as Othello) | 2006–2011 | 27,932 | 24,233 | 1.15 | 2013–2017 | 48,286 | 45,348 | 1.06 |
| SF Balboa Park (DBI issued units ÷ BPS SF County) | 2003–2008 | 14,682 | 13,187 | 1.11 | 2010–2014 | 14,522 | 12,871 | 1.13 |
| SF Glen Park | 2006–2011 | 11,661 | 10,065 | 1.16 | 2013–2017 | 20,973 | 18,971 | 1.11 |

**Caveats**
- **Seattle and Saint Paul** source homes use the assessor's year built. The counted path re-times 96% of Roosevelt's homes to SDCI permit years.
  - The code also prints a 2-year-shifted ratio. Othello: 1.05 and 1.13. Mount Baker: 1.48 and 0.97. They are in the CSV note column.
- **Salt Lake City** compares completions (year built) with permits.
- **Saint Paul** has a 1-year before window (66 homes against 22).
- **Charlotte's BPS** is the county-wide Mecklenburg office.
- **Saint Paul's source:** the counted table still says "Saint Paul parcels year built". The planned Met Council source swap does not show in the table's source column.
- **File:** `reference/tod_census_permit_check_2026-12-14.csv`, 242 rows. One row per case and window, plus extra source rows for Chicago and Austin. No ids or addresses.
- **Script:** `uv run --all-extras python scripts/report_tod_census_permit_check.py` rebuilds it from data/raw (network off).

## 2. The scripted big-lot check, R1–R4

**Sources:**
- `missing_middleware/tod/big_lot_check.py`
- [SCRIPTED_BIG_LOT_CHECK_PLAN.md](SCRIPTED_BIG_LOT_CHECK_PLAN.md) (plan v3; its "Audit fixes (v3)" section is binding)

**Scope.**
- The check covers every lot whose raw new homes in one window are 100 or more, in every place and role: reform, comparison, and the lots the fake stops draw from.
- A rule changes records only inside such a lot-window.
- The rules run in order, R1 → R2 → R3 → R4. Each sees what the earlier ones left.
- Where a place lacks the field a rule needs, that rule does not run there, and the log says so.

**New York and Philadelphia:**
- R1–R4 do not run there. Their own scripted rule rows apply instead (`scripts/build_tod_hand_check_rules.py`).
- Only rows whose evidence starts with "rule " are applied. The 43 Philadelphia rows set by an AI helper are dropped.

### The rules

| Order | Rule | What it tests | Thresholds (conventions, fixed before the run, not tuned) | What it changes |
|---:|---|---|---|---|
| 1 | R1 not homes | The lot's use or class code is on the place's cited list: hotel, motel, nursing or senior care, dorm, congregate or single-room housing (`reference/tod_r1_not_homes_codes.csv`, one line per code with its dictionary) | Lot-window 100+ homes | The lot's homes in that window count 0 |
| 2 | R2 same building, two records | A permit-only record and a completion-only record for one building, matched one-to-one, nearest pair first | Units equal within 1%; years within 2; lots within 150 m | The earlier record is kept; the later one counts 0 (on a tie, the permit is the earlier) |
| 3 | R3 re-issued permit | Permit records on the same lot (parcel) with the same unit count, issued 1 to 4 years after the last kept one | 20+ units per permit; 1 to 4 years | The later permit counts 0 (as Philadelphia's `phl_reissued`) |
| 4 | R4 more units than the building | 2+ permit records in the lot-window whose total is over 1.5 times the property file's unit count | 1.5×; runs only if the file's vintage is later than the window end + the place's completion lag | The window is scaled down to the property-file count |

- **R4 vintage convention:** the vintage is the year before the raw file's access year.

**Where each rule could run (set 1):**
- **R1 has a cited list for:**
  - Cook (Chicago, 10 codes);
  - Denver (10);
  - King (Seattle, 7);
  - Multnomah (Portland, 7).
- **R1 has no list for:**
  - Charlotte: "flagged: no dictionary reached";
  - Salt Lake City: "no not-homes class in the field";
  - Austin and Saint Paul: not in the plan's code-list set.
- **R2 runs only in Denver.** It needs permit-only and completion-only records side by side.
- **R3 runs in Denver, Charlotte, Portland and Austin**, the places with permit records.
- **R4 runs only in Denver** (vintage 2025 > 2017 + lag 0) **and Portland** (2025 > 2019 + lag 2).

### What it changed in the counted run

Counts come from `reference/tod_scripted_check_summary.csv`, counted tables. They cover the whole lot table, every band and role. "Lots in scope" means lot-windows of 100+ homes.

| Place | Rule | Window | Lots in scope | Lots changed | Homes removed |
|---|---|---|---:|---:|---:|
| Denver 2018 | R1 | before | 94 | 2 | 528 |
| Denver 2018 | R2 | before | 94 | 9 | 2,287 |
| Denver 2018 | R2 | after | 98 | 1 | 431 |
| Denver 2018 | R3 | before | 94 | 2 | 166 |
| Denver 2018 | R3 | after | 98 | 4 | 667 |
| Denver 2018 | R4 | before | 94 | 3 | 742 |
| Denver 2018 | R4 | after | 98 | 1 | 107 |
| Charlotte 2019 | R3 | before | 31 | 3 | 142 |
| Charlotte 2019 | R3 | after | 37 | 5 | 243 |
| Seattle Othello 2012 | R1 | after | 70 | 1 | 238 |
| Chicago, Portland, Mount Baker, Austin, Salt Lake City, Saint Paul | all | both | 5 to 85 | 0 | 0 |

- **Denver:** 22 lot-window changes, 4,928 homes removed. **Charlotte:** 8 changes, 385 homes. **Othello:** 1 change, 238 homes.
- **The Othello lot changes nothing within ¼ mile:** Othello's effect is 21.54 with and without the check. It is the same lot as Roosevelt's R1 change.
- **New York and Philadelphia rule rows** (applied instead of R1–R4; rows summed over rezonings, all bands; one lot can appear once per rezoning):

| City | Rule | Rows, before / after | Homes removed, before / after |
|---|---|---|---|
| New York | nyc_hotel | 683 / 1,623 | 95,221 / 237,650 |
| New York | nyc_superseded | 627 / 367 | 55,851 / 43,023 |
| New York | nyc_condo_hotel | 26 / 70 | 8,154 / 24,183 |
| New York | nyc_hotel_condo | 59 / 68 | 11,216 / 12,050 |
| New York | nyc_institution | 126 / 179 | 7,582 / 9,731 |
| Philadelphia | phl_reissued | 43 / 58 | 1,118 / 1,772 |
| Philadelphia | AI-helper rows (dropped, not applied) | 43 / 0 | 1,763 / 0 |

### Set 1 effect of the whole check

Source: `reference/tod_run_2026-12-11_no_check_by_place.csv`.

| Place | No check, per 100 ac | Counted, per 100 ac | Change |
|---|---:|---:|---:|
| New York | 28.14 | 19.58 | −8.56 |
| Denver | 132.33 | 124.01 | −8.32 |
| Charlotte | 28.36 | 28.10 | −0.26 |
| Philadelphia | 47.53 | 47.43 | −0.10 |
| The other 7 slots | same | same | 0 |
| **Mean of 11 slots** | **35.78 (10,699 WI homes)** | **34.21 (10,230 WI homes)** | **−1.57 (−469 WI homes)** |

- New York's rule rows and Denver's R1–R4 make up almost all of the −469.

## 3. Missing lot sizes (acres_land)

- **Code:** `scripts/fix_tod_station_acres.py` (`add_acres_land`). Every builder calls it before writing a lot table.
- **File:** `reference/tod_acres_fill_2026-12-14.csv` (per place and side; no ids).
- **Script:** `uv run --all-extras python scripts/report_tod_acres_fill.py --listing-order` rebuilds it.
  - Without `--listing-order`, New York comparison distinct acres are 26,577.7, not 26,575.6 (+2.1 acres, 0.008%).
  - Why: a lot point's acres can differ a little between rezonings. The file kept the first record, in directory-listing order.
- **Scope:** the tables the 2026-12-11 counted run read; ¼-mile band; implausible lots dropped.
- **Unit:** lots are lot records; acres are lot land acres counted once.

### How acres_land is made (2 steps)

1. **Land counted once (stacked records).**
   - Some parcel files give every condo-unit record the whole parcel's land.
   - Records with the same lot point (1 m) and the same recorded acres (0.0001) are one parcel.
   - acres_land = recorded acres ÷ number of such records.
   - This splits land; it fills nothing.
2. **Fill where acres are missing (census_fill_city_share).**
   - Each lot goes in its 2020 census block. Only block land within 1 mile of the city's stops counts.
   - Share = lot land ÷ block land, over the city's complete blocks (every lot has land), per band.
   - In each incomplete block: missing land = block land × share − land its lots already have.
   - That is split equally over the lots without land.
   - It is 0 when the known land already reaches the target (a known upward lean).
   - Recorded 0 acres stay 0 (a value, not a gap).
- **San Diego polygon fill** exists in the code but no set 1 or set 3 place uses it.

### Where acres come from, and who lacks them

| Place | Acres source | Lots lacking acres (¼ mile) | Why |
|---|---|---:|---|
| New York | MapPLUTO 18v1 lot area | 0 | — |
| Philadelphia | Water Dept parcel polygon area | 0 | — |
| Chicago 2015 | Cook Assessor land sq ft (residential, condo, commercial sheets) | 34,079 | No sheet covers them: exempt, vacant, other commercial/industrial, railroad. Under 200 sq ft also set empty. Parcel shapes not fetched (licence only "See Terms of Use"). |
| Denver 2018 | Denver parcels LAND_AREA | 26 | Blank field (commercial condo, possessory-interest and similar records) |
| Salt Lake City 2010 | Salt Lake County PARCEL_ACRES | 51 | Blank field (no use code on the record) |
| Saint Paul 2011 | Ramsey County ParcelSquareFeet | 3 | Blank field (public lots) |
| Charlotte 2019 | Mecklenburg gisacres | 0 | Stacked condo records only (split) |
| Portland 2020 | Metro taxlots A_T_ACRES | 0 | — |
| Austin 2009 (swap) | City Land Use Inventory polygon area | 0 | — |
| Seattle (Mount Baker, Othello, Roosevelt) | King County Assessor LOTSQFT | 1 (comparison, shared) | Record placed with no lot size |
| SF Balboa Park, Glen Park | SF parcel polygon area (condo set = one lot) | 0 | — |

- Lots that lack acres hold almost no homes. In Chicago they hold 892 of 310,571 existing homes, 0 before-window and 1 after-window new home.
- **Chicago:** 4,065 of the 34,079 filled lots got 0 acres (their blocks' known land already met the share).

### Filled lots and acres, ¼ mile, set 1

| Place | Reform lots | Reform lots filled | Reform acres | Reform acres filled | Share filled | Comp. lots | Comp. lots filled | Comp. acres | Comp. acres filled | Share filled |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Chicago 2015 | 93,162 | 27,730 | 15,317.4 | 4,754.7 | 31.0% | 27,297 | 6,349 | 5,867.0 | 2,133.3 | 36.4% |
| Salt Lake City 2010 | 3,693 | 28 | 1,209.4 | 55.2 | 4.6% | 2,394 | 23 | 1,021.6 | 3.8 | 0.37% |
| Saint Paul 2011 | 3,573 | 3 | 818.9 | 4.4 | 0.53% | 2,573 | 0 | 345.0 | 0 | 0% |
| Denver 2018 | 2,366 | 3 | 372.2 | 1.2 | 0.32% | 9,808 | 23 | 2,231.1 | 6.4 | 0.29% |
| Seattle MB / Othello | 947 / 1,030 | 0 | 138.9 / 145.7 | 0 | 0% | 1,589 (shared) | 1 | 579.0 | 0.2 | 0.04% |
| NY, PHL, Charlotte, Portland, Austin | — | 0 | — | 0 | 0% | — | 0 | — | 0 | 0% |

**Set 1 totals** (NY and Philadelphia lots counted once by lot point; the shared Seattle comparison once):

- These totals count Mount Baker's and Othello's reform lots separately and merge stacked records by point. So they differ slightly from section 4's distinct totals (reform 37,849.6, comparison 43,144.7). The filled share is the same to 0.1 point.


| Side | Lot acres, ¼ mile | Acres filled | Share filled | Share filled without Chicago |
|---|---:|---:|---:|---:|
| Reform | 37,919.6 | 4,815.4 | 12.7% | 0.27% |
| Comparison | 43,115.5 | 2,143.7 | 4.97% | 0.03% |

- Summed over rezonings instead (each NY and PHL lot once per case): reform 50,551.8 ac, 9.5% filled. Comparison 672,533.0 ac (most of it NY's 485,151), 0.32% filled.
- **Set 3 added cases** (Roosevelt, Balboa Park, Glen Park): 0 reform lots filled; 1 shared Seattle comparison lot (0.22 ac).

### Stacked records split (not a fill)

| Place | Reform lots split | Reform acres: recorded → once | Comp. lots split | Comp. acres: recorded → once |
|---|---:|---|---:|---|
| Charlotte 2019 | 1,276 | 4,628.8 → 2,061.6 | 2,775 | 2,612.8 → 887.6 |
| Saint Paul 2011 | 280 | 822.9 → 814.6 | 1,662 | 388.3 → 345.0 |
| Denver 2018 | 234 | 379.2 → 371.0 | 3,729 | 2,364.8 → 2,224.7 |
| Chicago 2015 | 530 | (included above) | 19 | — |
| New York | 28 (summed over cases) | 8,562.2 → 8,561.3 | 549 | 485,168.7 → 485,151.0 |

### What it means for the effect

- The effect is new homes per 100 lot acres a year. Filled acres change only the denominator.
- Only Chicago matters: about a third of its ¼-mile lot acres are filled, slightly more on the comparison side (36.4% vs 31.0%).
- Other places' filled acres are under 5% (SLC reform) and mostly under 1%.
- The fill was approved by the owner on 2026-11-02.
- Its per-city report (`reference/tod_station_acres_census_fill.csv`) is not in this clone's working tree.

## 4. Exact counts, set 1 and set 3's added cases

- **Source:** the counted lot tables the run read (`case_sources()`):
  - Austin from the swap;
  - Roosevelt from candidates;
  - San Francisco from `sf__santarosa_in`.
- **Filters:** ¼-mile band, implausible lots dropped.
- **Stations** are deduplicated by `stop_key`.
- **Lots** are deduplicated across rezonings by lot point (1 m). Stacked condo records within one rezoning stay separate, with their split land.
- **File:** `reference/tod_study_set_counts_2026-12-14.csv`.
- **Stop types:** every station is rail or streetcar. No bus stops, rapid or ordinary, are counted in any training place.
  - Chicago's 194 reform stations are 121 CTA rail and 73 Metra.
  - The stop table has BRT only for LA and Wisconsin.

### Set 1, per place

| Place | Rezonings | Reform stations, sum over rezonings / distinct | Comparison stations, sum / distinct | Reform lots, distinct | Comparison lots, distinct | Reform lot acres, distinct | Comparison lot acres, distinct |
|---|---:|---:|---:|---:|---:|---:|---:|
| New York | 23 (21 with an effect) | 159 / 129 | 7,632 / 426 | 52,656 | 240,662 | 6,843.9 | 26,604.8 |
| Philadelphia | 83 (64 with an effect) | 334 / 149 | 2,680 / 89 | 107,581 | 63,191 | 7,501.5 | 4,765.8 |
| Seattle (Mount Baker + Othello) | 2 | 4 / 3 | 20 / 10 | 1,301 | 1,589 | 209.5 | 579.0 |
| Austin | 1 | 5 | 1 | 1,086 | 8 | 452.0 | 123.3 |
| Charlotte | 1 | 23 | 18 | 4,167 | 4,663 | 2,061.6 | 887.6 |
| Chicago 2015 | 1 | 194 | 74 | 93,162 | 27,297 | 15,317.4 | 5,867.0 |
| Denver | 1 | 5 | 27 | 2,366 | 9,808 | 372.2 | 2,231.1 |
| Portland | 1 | 75 | 13 | 12,488 | 502 | 3,063.2 | 719.5 |
| Salt Lake City | 1 | 16 | 11 | 3,693 | 2,394 | 1,209.4 | 1,021.6 |
| Saint Paul | 1 | 10 | 4 | 3,573 | 2,573 | 818.9 | 345.0 |
| **Total** | **115** | **825 / 609** | **10,480 / 673** | **282,073** | **352,687** | **37,849.6** | **43,144.7** |

### Counted more than once

| Measure | New York | Philadelphia | Set 1 |
|---|---:|---:|---:|
| Stations that are reform in one rezoning and comparison in another | 106 | 36 | 142 |
| Comparison stations that are never reform | 320 | 53 | 531 |
| Distinct stations, any role | 449 | 202 | 1,140 |
| Reform lot rows, summed over rezonings | 64,597 | 265,387 | 452,496 |
| Comparison lot rows, summed over rezonings | 4,560,199 | 2,049,208 | 6,659,830 |
| Reform acres, summed over rezonings | 8,561.3 | 18,411.1 | 50,551.8 |
| Comparison acres, summed over rezonings | 485,151.0 | 175,028.9 | 672,533.0 |
| Lot points that are reform in one rezoning and comparison in another | 42,256 | 28,761 | 71,017 |

- **Seattle:** 676 reform lots belong to both Mount Baker and Othello. One reform station is shared. The 10 comparison stations are the same for both.
- **Distinct lot points** (stacked records merged): 278,395 reform and 343,115 comparison.

### Distinct stations by type, set 1

| Type | Reform | Comparison |
|---|---:|---:|
| Heavy rail (New York, Philadelphia, Chicago CTA) | 288 | 459 |
| Commuter rail (Philadelphia, Chicago Metra, Austin, Denver) | 104 | 80 |
| Light rail | 94 | 65 |
| Light rail or trolley (Philadelphia) | 86 | 52 |
| Streetcar (Portland reform, Charlotte comparison) | 37 | 17 |

### Set 3's added cases

| Case | Reform stations | Comparison stations | Reform lots | Comparison lots | Reform acres | Comparison acres |
|---|---:|---:|---:|---:|---:|---:|
| Seattle Roosevelt 2012 | 1 (light rail) | 10 (Mount Baker and Othello's) | 571 | 1,589 | 69.2 | 579.0 |
| San Francisco, 2 cases, sum / distinct | 9 / 8 (7 tram or light rail, 1 subway) | 18 / 11 | 5,908 / 4,996 | 8,426 / 5,576 | 590.4 / 521.7 | 1,099.0 / 661.5 |

- **Santa Rosa** is in both SF cases.
- **Set 3 totals, distinct:**
  - 118 rezonings;
  - 618 reform and 684 comparison stations (1,160 in any role);
  - 287,640 reform and 358,263 comparison lots;
  - 38,440.6 reform and 43,806.1 comparison acres.
- **Set 3's Seattle place:** 4 distinct reform and 10 comparison stations.

## 5. Prediction test (hold-out)

### How the other scenarios did it

- **ADU** (MODEL_AND_ASSUMPTIONS Part A, "Held-out test"):
  - Each of the 7 non-California statewide-law states is hidden in turn, the model is refitted, and it predicts that state's permits per 1,000 single-family homes a year.
  - RMS log miss 0.136. The tool's 90% range is ± t(6) 1.943 × that. All 7 hidden states fell inside ranges built from the other 6.
- **Middle housing** (`docs/middle/TEST3_5_7_RESULTS.md`, Test 5):
  - Each case is predicted by the mean of the others, and the miss is recorded.
  - RMS miss: 0.27 per 1,000 single-family homes a year for 4 states, 1.02 for 5 cities. Supporting only. The tool's range comes from fake law states.
- **TOD earlier** (MODEL_AND_ASSUMPTIONS_TOD section 4, item 3):
  - The per-acre method predicted in advance that Madison's 2023 overlay would add 0.25 homes per acre a year. The measured effect was 0.08 (90% interval −0.17 to +0.31): "passed, but only weakly".
  - That method no longer sizes the line, so there is no Wisconsin test of the adopted sizing.

### Result: "Post hoc check, not in the tool"

- The method was locked in commits 0d80c42e and 9214c862 (see the end).
- **Files:**
  - `reference/tod_prediction_check_2026-12-14.csv`, `reference/tod_holdout_fake_range_2026-12-14.csv`, `reference/tod_holdout_check_2026-12-14.json` (t-interval);
  - `reference/tod_holdout_fake_range_2026-12-14.csv` (fake-stop range);
  - `reference/tod_holdout_check_2026-12-14.json` (tool shape, WI homes).
- **Set 1 here has 10 places,** with Seattle as one place. Its plain mean is 32.78 per 100 ac (9,801 WI homes). The counted 34.21 uses 11 slots.

| Version | Places | RMS miss, per 100 ac | RMS miss, WI homes | Inside 90% t-interval | Inside the others' min–max | Inside own fake-stop range |
|---|---:|---:|---:|---|---|---|
| Set 1 (Seattle = Mount Baker + Othello) | 10 | 42.47 | 12,698 | 8 of 10 | 8 of 10 | 7 of 10 |
| With post hoc places (Seattle incl. Roosevelt; SF one place) | 11 | 65.74 | 19,656 | 10 of 11 | 9 of 11 | 5 of 11 |

**Set 1, per held-out place.**
- Columns: actual, prediction and miss are per 100 ac; "WI" is the miss in WI homes.
- "t" is the 90% t-interval. "Fake" is the prediction plus the place's own fake 5th to 95th percentile.

| Held out | Actual | Predicted | Miss | Miss, WI | t-interval | In t? | Fake range | In fake? |
|---|---:|---:|---:|---:|---|---|---|---|
| New York | 19.58 | 34.25 | −14.67 | −4,386 | −49.0 to 117.5 | yes | 15.9 to 48.3 | yes |
| Philadelphia | 47.43 | 31.15 | +16.28 | +4,866 | −51.9 to 114.2 | yes | 20.6 to 48.4 | yes |
| Austin | 23.16 | 33.85 | −10.69 | −3,197 | −49.6 to 117.3 | yes | −31.9 to 96.4 | yes |
| Charlotte | 28.10 | 33.30 | −5.20 | −1,554 | −50.4 to 117.0 | yes | 4.5 to 61.7 | yes |
| Chicago | 6.57 | 35.69 | −29.12 | −8,708 | −45.9 to 117.2 | yes | 27.7 to 43.7 | **no** |
| Denver | 124.01 | 22.64 | +101.37 | +30,310 | −28.1 to 73.4 | **no** | −127.4 to 131.9 | yes |
| Portland | −32.76 | 40.06 | −72.82 | −21,773 | −28.7 to 108.8 | **no** | 19.4 to 58.7 | **no** |
| Salt Lake City | 48.12 | 31.07 | +17.05 | +5,098 | −51.9 to 114.1 | yes | 3.2 to 59.5 | yes |
| Saint Paul | 15.02 | 34.75 | −19.74 | −5,901 | −48.0 to 117.5 | yes | 26.5 to 43.0 | **no** |
| Seattle | 48.57 | 31.02 | +17.54 | +5,245 | −51.9 to 114.0 | yes | −47.9 to 110.1 | yes |

**With the post hoc places.**
- The other 9 places miss as in set 1, shifted by the higher mean. Full rows are in the CSVs.
- Misses outside a range:
  - **Seattle:** +163.53 per 100 ac (+48,895 WI homes). It is outside the t-interval, the min–max and its fake range.
  - **Portland:** −83.57, outside its fake range and the min–max.
  - **Outside their fake ranges only:** New York −26.01, San Francisco −42.82, Chicago −40.32 and Saint Paul −31.02.
  - **Denver** +88.88 is now inside the t-interval, because Seattle widens it.

**Reading.**
- **The t-interval** covers about 9 in 10 places, as built: 8 of 10 and 10 of 11. But it is wide, about ±83 per 100 ac (±25,000 WI homes) for one new place.
- **The fake-stop ranges miss more often:** 7 of 10 and 5 of 11. They hold only within-place noise from where stations sit and from lumpy projects. Real places also differ in their true effects, and these ranges leave that out.
- **Both say one new place is hard to predict:** the RMS miss is 12,698 WI homes for set 1.

### Is the fake-stops 90% range the right object for "9 times out of 10"?

- **What it is:**
  - The headline range (3,830 to 16,745 WI homes) is the real 11-slot mean minus the fakes' 95th to 5th percentile.
  - It answers one question: how far could the 11-place mean move from station-placement noise alone, in these same 11 places?
- **What it covers:**
  - which stations are reform and which comparison;
  - lumpy projects;
  - the shared within-city draw.
- **What it does not cover:**
  - **Which places were studied.** Between-place differences are not resampled. Leave-one-out moves the central 7,545 to 12,232.
  - **Whether Wisconsin behaves like the average place.** That transfer error is the one this hold-out check measures.
  - The scale inputs (4,874.1 ac × 1.2269).
  - Data errors beyond R1–R4.
  - Demand shift (section 6).
- **So it is not a "Wisconsin lands inside 9 times out of 10" range.**
  - It is a 90% range for the measured mean under station-placement noise.
  - A prediction range for one new place is much wider (the t-interval above).
  - Wisconsin is many station areas in 8 places, not one new place. So the right width for Wisconsin lies between the two.

## 6. Demand shift (existing evidence; nothing rerun)

| Check | File | Result | Reading |
|---|---|---|---|
| Net within 1 mile | `reference/tod_net_one_mile.csv` | ¼ mile 10,028 (4,866 to 15,361). Ring ¼–½: −1,713 (−8,181 to 4,255). Ring ½–1: −1,174 (−6,078 to 4,199). **Net within 1 mile 7,141 (−4,656 to 19,117)**; 17.4% of draws below 0 | The outer rings lean negative, but every ring's range spans 0 |
| S1, Salt Lake City (suburban TRAX stops against the in-city comparison stops) | `reference/tod_shift_s1.csv` | Smallest detectable 46.5 per 100 ac (0.97× the effect, 48.1). Shift 9.0 (−22.1 to 39.7) | Can't tell. The largest shift the data allow is 0.83× the effect |
| S1, Seattle | SHIFT_TEST_PLAN section 8 | Smallest detectable 122 (Mount Baker, 1.6×) and 153 (Othello, 7.1×) | Not run |
| S2, comparison stops against the rest of the metro | `reference/tod_shift_s2_power.csv` | Chicago only. Smallest detectable dip 11.7 per 1,000 suburb homes a year; largest plausible 0.65 (18× smaller) | Not run |
| S3, power for a city against its metro | `reference/tod_shift_s3_power.csv` | Pooled smallest detectable 6.1 (metro) and 3.9 (similar cities) per 1,000 city homes a year, against a gain of 0.97 | Whole-city data can't answer this; S4 not run |

- **Units:**
  - Net within 1 mile: WI homes, Years 1–5. Its range is the place bootstrap, not the fake stops.
  - S1: per 100 ac.
- **Data vintage:**
  - All of these ran on 2026-12-04 (commits 7407e0ff, 297f3c56, 983bee89, d4f2331a).
  - They used the old data: the 10,028 central, AI-helper rows, the old Austin table.
- **No rerun on today's data.** No commit since 2026-12-05 touches these files or scripts, and the 2026-12-11 run doc does not rerun them.

## 7. Why 100+ homes (R3: 20+ units), and R1 and R4 at every size

### (c) The stated reasons for each threshold

- **100+ homes in a lot-window:** this scope is inherited, not derived.
  - The rules replace the AI-helper hand check, which covered "every lot with 100 or more new homes" (plan, "Why"). The 34 errors the rules generalise were all found in that scope.
  - That hand check began because big projects dominate: lots with 100+ new homes carried 53% (LA), 61% (San Diego) and 69% (Honolulu) of new homes (STATION_AREA_PLAN, step C).
  - Audit fix 4 widened it to every 100+ lot in every role, so fakes and reals are cleaned alike.
  - Audit fix 5 fixes "lots: 100+ homes in a window" as a convention, "not tuned". No test of smaller sizes is cited.
- **R3, 20+ units:** copied from Philadelphia's `phl_reissued` rule ("the same unit count (20+) permitted again 1–4 years later"). No other reason is given.
  - New York's rules also look only at jobs of 20+ units (`build_tod_hand_check_rules.py`).
- **R2 (1%, 2 years, 150 m) and R4 (1.5×):** "fixed in advance … the audit may change them before the run, but not after". No empirical reason is given.
- **Partial cover below 100 already exists in the builders:**
  - Saint Paul hotel and nursing-home units are dropped (3,668).
  - `cluster_west` zeroes storage, hotel and nursing units at every size.
  - Condo master and twin records are removed (Denver 47,069 homes).

### (a) Small records that R1 or R4 would change at every size (set 1)

- **Unit:** lot-windows (one lot in one window) with under 100 raw homes, counted only where the rule would change them.
- **File:** `reference/tod_r1_r4_small_records_2026-12-14.csv`.
- **Only these places could change:** R1 runs only where a cited list exists (Chicago, Denver, Portland, Seattle), and R4 only in Denver and Portland.
- **Never touched:** New York, Philadelphia, Charlotte, Salt Lake City, Saint Paul and Austin. Chicago has none.

**¼ mile, by side and size (homes in the lot-window)**

| Place | Rule | Side | Size | Lot-windows | Homes recorded | Homes removed |
|---|---|---|---|---:|---:|---:|
| Denver | R4 | reform | 2–4 | 28 | 59 | 31 |
| Denver | R4 | reform | 5–19 | 1 | 13 | 12 |
| Denver | R4 | reform | 20–99 | 1 | 22 | 21 |
| Denver | R4 | comparison | 2–4 | 92 | 201 | 109 |
| Denver | R4 | comparison | 5–19 | 5 | 35 | 30 |
| Portland | R4 | reform | 2–4 | 13 | 30 | 17 |
| Portland | R4 | reform | 5–19 | 5 | 39 | 34 |
| Seattle Mount Baker | R1 | comparison | 1 | 1 | 1 | 1 |
| Seattle Othello | R1 | comparison | 20–99 | 2 | 129 | 129 |

**All bands (to 1 mile), lot-windows / homes removed**

| Place | R1 | R4 |
|---|---|---|
| Denver | 3 / 101 | 557 / 870 |
| Portland | 5 / 20 | 183 / 439 |
| Seattle Mount Baker | 2 / 7 | not run |
| Seattle Othello | 3 / 135 | not run |

- **Most small R4 hits are 2–4 home lots**, where 2+ permits exceed 1.5 times the property file's count.
- Some may be real: for example a lot split, or a house plus an ADU, recorded against a 1-unit parcel. This check cannot tell which.

### (b) Set 1 central with R1 and R4 at every size

"Sensitivity only, not the counted path." R2 and R3 are unchanged. The unpatched run reproduced 34.2136 per 100 ac (10,230) first.

| Place | Counted, per 100 ac | R1 and R4 at every size | Change |
|---|---:|---:|---:|
| Denver | 124.01 | 123.70 | −0.31 |
| Portland | −32.76 | −32.48 | +0.28 |
| Seattle Mount Baker | 75.59 | 75.57 | −0.03 |
| Seattle Othello | 21.54 | 23.71 | +2.18 (comparison homes removed) |
| The other 7 slots | same | same | 0 |
| **Central (11-slot mean)** | **34.21 = 10,230 WI homes** | **34.41 = 10,287 WI homes** | **+0.19 = +57 WI homes** |

- **File:** `reference/tod_r1_r4_every_size_2026-12-14.csv`.
- **No fake draws were run**, so this gives no range.
- **Reading:** small records R1 and R4 can see move the central by +57 homes, under 1%. Small records in places without the needed fields are not tested by this.

---

# Locked methods (as committed before computing)

### Item 5: prediction check, method (locked before computing)

**Label:** "Post hoc check, not in the tool." It sits beside the fake-stops range. It is not a new range.

**Place effects.**
- Read from `reference/tod_run_2026-12-11_place_effects.csv`.
- Set 1 has 10 places. Seattle is one place: the mean of Mount Baker (75.59) and Othello (21.54).
- The post hoc set has 11 places:
  - Seattle is one place: Mount Baker, Othello and Roosevelt (191.88).
  - San Francisco is one place: Balboa Park and Glen Park (4.29).

**Steps, for each set:**
1. **Hold out** each place in turn.
2. **Predict** the held-out place: the plain mean of the other places' effects.
3. **Miss** = actual − predicted. Give it per 100 ac and in WI homes (× 299.00).
4. **RMS miss** = the square root of the mean squared miss over all held-out places.
5. **90% prediction interval** from the other n − 1 places only:
   - predicted ± t(0.95, df = n − 2) × s × √(1 + 1/(n − 1));
   - s is the standard deviation of the other places' effects.
   - Count how many held-out places fall inside. Expect about 9 of 10.
6. **Distribution-free version:** is the held-out place between the others' minimum and maximum?
   - For exchangeable places, the chance is (n − 2)/n: 80% for set 1 (n = 10), 82% for the post hoc set (n = 11).
7. **Report both sets:** set 1, and the set with the post hoc places.

**Rules:**
- No weights, trimming or transforms.
- No tuning: the t multiplier and the formula are fixed above.

### Item 7: big-lot rules at every size, method (locked before computing)

**Code:** `scratchpad/m7/small_records.py`. It is a scratch script and changes no tool file.

**Approach:**
- The script copies `big_lot_check.check` and changes 2 lines:
  - **R1:** drop the `& E._scope.values` term, so a listed use code zeroes the lot's homes in any lot-window, at any size.
  - **R4:** use `S = E[m]` in place of `E[m & E._scope.values]`, so the cap tests every lot-window. The 2+ permit-record and vintage conditions stay.
- R2 and R3 are unchanged: 100+ lot-windows only. R3 also keeps its 20+ units per permit.
- New York and Philadelphia are unchanged. R1–R4 never run there; their rule rows apply.

**(a) Counts:**
- Per set 1 case, take the lot-windows under 100 raw homes that R1 or R4 would change at every size.
- Group them by raw homes in the lot-window: 1, 2–4, 5–19, 20–99.
- Give lot-windows and homes recorded, and homes removed.
- Show the ¼-mile band, by reform and comparison, and all bands.

**(b) Central:**
- Set 1 through the counted path: `load_cases(case_sources(AUSTIN_SWAP))`, then `real_by_place` and the mean × 299.00.
- Report it beside 10,230, after checking that the unpatched run reproduces 34.2136 per 100 ac (10,230).
- Label: "Sensitivity only, not the counted path."
- No fake draws.

**(c) Reasons:** quote the plan's stated reason for each threshold.

### Item 5 addition (owner): range from each place's own fake stops (locked before computing)

Written 2026-12-14 and committed in 9214c862 at 18:12:10 UTC, as a second locked commit. The first method commit was 0d80c42e.

**The range, for each held-out place p:**
- Centre it on p's prediction: the mean of the other places, as above.
- **90% range** = prediction + p's own fake 5th percentile to prediction + p's own fake 95th percentile.
  - The fakes come from the shared-draw main job, 10,000 sets, seed 20261207.
  - The fake effect stands for the noise a real place would show with no reform effect.
  - So a place's actual effect = its true effect + noise like its fakes.
- **Inside:** low ≤ actual ≤ high. Report the count inside, for example "8 of 10".

**Where each place's fake percentiles come from:**
- **Set 1:** `reference/tod_run_2026-12-11_fake_stops_by_place.csv`, job `set1_shared_main`.
- **Seattle as one place (set 1):** the per-set mean of the Mount Baker and Othello fakes from `run_2026-12-11/work/set1_shared_main.pkl`, read only, then its 5th and 95th percentiles.
  - If the pickle holds no per-set place values, take the Mount Baker and Othello percentiles averaged instead, and say so.
- **Post hoc set:** job `set3_shared_main`. Seattle (3 cases) and San Francisco (2) are already one place each there.

**Units and labels:**
- Give misses, ranges and RMS per 100 ac and in WI homes (× 299.00).
- Label it "Post hoc check, not in the tool".

**Tool-shape JSON:** `reference/tod_holdout_check_2026-12-14.json`, one object per version, in WI homes:
`{id:"holdout", title:"Hold Out Prediction", rms_miss, unit, inside:{count,total}, rows:[{place, actual, predicted, low, high, miss, inside}]}`.

The t-interval and min-max checks above stay as given.

## Timing note (audit, 2026-12-14)

- **Commit times (UTC):**
  - 0d80c42e at 18:05:51 locked the t-interval method;
  - 9214c862 at 18:12:10 locked the owner's fake-range addition;
  - bd9a2a35 at 18:14:28 holds the results.
- **The result files** (`tod_prediction_check`, `tod_holdout_fake_range`) were both written at 18:12:33, after both locks. On the file record, the t-interval result was not seen before the fake-range addition. The fake-range version is still labelled as added after the first lock.
- **Reading:**
  - The fake-stops spread measures chance within one place. It misses real differences between places.
  - One new place can miss the average by about 12,700 homes, wider than the tool range's half-width (about 6,450).
- **For scale only (not locked, not a new range):** a t(0.95, 9) interval for the 10-place mean gives 2,818–16,784 WI homes. The fake-stops range is 3,830–16,745.
- **Post hoc set (5 of 11):** the misses there are driven by Roosevelt and San Francisco.
