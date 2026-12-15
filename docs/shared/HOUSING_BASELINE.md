# All-housing baseline (shared by the parking and TOD scenarios)

**Ownership (from 2026-11-05, owner's request):** the baseline thread owns all edits to this doc and to the baseline's code, tests and data (listed under "Owned files" below). The parking thread built versions 1–3 and handed them over; other threads propose baseline changes through the coordinator. Any change is flagged for its effect on the ADU, TOD and parking scenarios before it lands.

Written 2026-10-26 by the parking conductor. Status: **version 6 (2026-12-11), Census only.** Every number comes from Census permit files as published. There is no city data, no hand-set gap years, no fill for places with no report, and no ACS adjustment (owner, 2026-12-11: "Census only is fine for the baseline ... keep it simple"). The statewide central is the Census state file's 2023–2025 average × 5, the same rule as the 50-state range test. The central falls from 125,081 (version 5) to 118,148. Earlier versions: v5 (2026-12-09) filled under-reporting places, Milwaukee included, by an ACS screen; v4 (2026-11-05) set the all-states 90% range, unchanged here; v3 filled not-reported and screened places with their class rate; v2 estimated Milwaukee apartments from the city property file. A test of the ACS screen in the 50-state range test changed little and was dropped ([BASELINE_ACS_GATE_RESULTS.md](BASELINE_ACS_GATE_RESULTS.md)).

## What it answers

How many housing units Wisconsin would permit each year in 2027–2031 under current law, by municipality and by building size, with a range. Every reform scenario's addition is measured against it.

**Answer.** Under current law, Wisconsin would permit about 118,000 housing units over 2027–2031 (118,148), or about 23,600 a year. The range, which aims at 90%, is 53,834 to 208,537 units over the five years. For comparison, Census published 117,405 units for Wisconsin over 2021–2025.

| Building size | 2027–2031 low | 2027–2031 central | 2027–2031 high | 2021–2025 permitted (Census as published) |
| --- | ---: | ---: | ---: | ---: |
| 1 unit | 28,667 | 62,915 | 111,048 | 62,600 |
| 2 units | 3,545 | 7,780 | 13,732 | 7,768 |
| 3–4 units | 292 | 642 | 1,133 | 651 |
| 5+ units | 21,330 | 46,812 | 82,625 | 46,386 |
| All | 53,834 | 118,148 | 208,537 | 117,405 |

Columns may not add exactly because of rounding. All figures are housing units authorized by building permits (at permit issuance). Source: `reference/housing_baseline_statewide_by_year.csv`.

## Source and unit

- **Census Building Permits Survey (BPS)**, annual place files for Wisconsin, 2015–2025, parsed by the foundation build (`data/processed/foundation/bps_place_annual.parquet`; see [census_bps.md](../data-sources/census_bps.md)). Public domain.
- **BPS state annual files, 1990–2025**, used only for the long-run range (fetched automatically by `scripts/build_housing_baseline.py` from `https://www2.census.gov/econ/bps/State/st{year}a.txt`, with URL, date, bytes and SHA-256 in `data/raw/census_bps_state/_downloads.json`).
- **Unit:** housing units in new buildings authorized by permit, by building size: 1 unit, 2 units, 3–4 units, 5+ units. The BPS "estimate" columns are used (reported values plus Census imputation for months a place did not report), so the places add up to the published state total.
- **Not counted by BPS:** units added inside existing buildings (most conversions and many ADUs), and demolitions. Permits are not completions.

## How it is built

1. **Allocate each BPS row to a municipality piece** (the 1,925 municipality pieces the ADU tool uses, `muni:<geoid>`; the files have 1,926 area ids with the `unallocated` row):
   - a place that matches one municipality piece gets all of its units (observed);
   - a municipality split across counties is split by each piece's share of one-unit detached homes (assumed; the foundation crosswalk);
   - a county row covering towns without their own BPS row is split each year among those towns by one-unit detached homes (assumed; the foundation allocation table).
2. **Reconcile to the state.** An explicit `unallocated` row holds the difference between the published state total and the sum of the municipality pieces, for each year and building size. It is small: between −55 and 0 units per year in 1-unit buildings (the place rows slightly exceed the state file in some years) and 0 in the other sizes. `reference/housing_baseline_reconciliation.csv` shows the check for every year and size.
3. **Census as published (version 6).** Every Census value is used as published, including Milwaukee's zeros for 3–4 and 5+ unit buildings in 2020, 2023 and 2025. Earlier versions treated those zeros as missing, used the city property file, or applied an ACS screen; all are dropped. Milwaukee's likely under-count is stated under Limitations instead.
4. **Choose the projection by a held-out-year test.** Each candidate predicts each municipality's average annual units by building size over the next up to five years, using only data up to an origin year (origins 2019, 2020, 2021 and 2022, scored on 2020–2025). The candidates were a flat average of the last 1, 2, 3, 4 or 5 years, and the same 3- or 5-year level scaled by the state's straight-line trend (fitted over 5 years or over all years). The score is the municipality-level error per unit permitted, over all building sizes. **The flat average of the last three years (2023–2025) predicted best.** Its error was 0.545 units of error per unit permitted, against 0.546 to 0.599 for the other multi-year candidates and 0.628 for the last year alone (version 6). The 50-state test picked the same rule for the state total ([BASELINE_BAKEOFF_RESULTS.md](BASELINE_BAKEOFF_RESULTS.md)). The trend candidates did worse because past trends did not persist. Source: `reference/housing_baseline_window_choice.csv` and `reference/housing_baseline_holdout.csv`.
5. **Projection.** The statewide total for each building size is the Census state file's 2023–2025 average, for 2026 (a bridge year, shown but not in five-year totals) and each of 2027–2031. Each municipality gets its own 2023–2025 average, scaled so the municipalities and the `unallocated` row add to the state total exactly (the scaling only corrects for places that reported in fewer than three years). Places with no permit data in 2023–2025 (24 municipality pieces, flagged `no_data_in_window`) are 0.
6. **Range: 90%, from all states' history (version 4).** The same flat 3-year rule was replayed for every state and every start year 1992–2020, comparing each five-year forecast with what was actually permitted. The low and high multipliers, 0.4556 and 1.7650 times the central, are the quantile pair calibrated to hold 90% of held-out states' outcomes when each state was left out in turn (method A, round 4). One pair is applied to every building size and every place, so sizes and places move together. **Track record:** the range held Wisconsin's actual five-year total in 12 of 12 checks for forecasts made in 2009–2020, and 88.3% of checks in the other 50 states (a window chosen after the results). That is short of 90% but within noise (bootstrap 76.8–98.3%). It missed all four forecasts made in 2005–2008, during the run-up to the crash, as every method tested did. **Only the statewide five-year total was tested.** The per-size and per-place ranges use the same multiplier pair and are not calibrated on their own; 5+ unit buildings likely swing more than the total. Source: `reference/housing_baseline_band.csv`; the testing is in `docs/shared/BASELINE_BAKEOFF_RESULTS.md` and `BASELINE_RANGE_*_RESULTS.md`.
   - **Version 3's range, kept as a sensitivity** (`reference/housing_baseline_band_wisconsin_v3.csv`). For every year from 1992 to 2020, the 3-year state average was compared with what Wisconsin actually permitted in the next five years (29 five-year periods per building size). The low and high cases use the 10th and 90th percentile of those outcomes, by building size: 0.49 and 1.29 times the central for 1-unit buildings, 0.39 and 1.91 for 2 units, 0.30 and 1.20 for 3–4 units, and 0.59 and 1.53 for 5+ units. The worst five-year period on record was 2007–2011, when Wisconsin permitted 0.40 times as many units as the 3-year average before it. Source: `reference/housing_baseline_band_wisconsin_v3.csv`, `reference/housing_baseline_long_run_ratios.csv`. It was an 80% range, and it held only 6 of 12 Wisconsin checks for 2009–2020 out of sample.
   - The low and high cases apply the same multiplier to every municipality, so building sizes and places move together; the statewide low and high are their sums and are not independent.
   - A narrower range from the recent held-out test alone is kept as a sensitivity (`reference/housing_baseline_band_recent.csv`). In all four recent tests the flat average under-predicted every building size except 3–4 units, because permits rose over 2015–2025, so that range runs almost only upward (1.00 to 1.46 times central for 5+ units).

## Where the baseline sits

Multifamily permits are concentrated. Ten municipalities hold 25,521 of the 46,812 units projected in 5+ unit buildings over 2027–2031 (55%). Madison alone is projected at 13,182, then Eau Claire (2,302), DeForest (1,632), Fitchburg (1,603), Glendale (1,415), Middleton (1,248), West Allis (1,108), Green Bay (1,075), Grand Chute town (1,032) and Racine (923). Milwaukee is projected at 672 homes of all sizes (see Limitations). Source: `reference/housing_baseline_by_area.csv`.

## Files

| File | What it holds |
| --- | --- |
| `reference/housing_baseline_history.csv` | Municipality piece × year, 2015–2025: units by building size, all units, how each value was allocated |
| `reference/housing_baseline_by_area.csv` | Municipality piece × building size: name, county, context, ACS housing units, method, annual and five-year low/central/high, flag for no data in the window |
| `reference/housing_baseline_by_county.csv` | County × building size: the same, summed |
| `reference/housing_baseline_statewide_by_year.csv` | State × year × building size (and all): observed 2015–2025, projected 2026–2031 |
| `reference/housing_baseline_reconciliation.csv` | Year × building size: published state, allocated, unallocated, check (the Milwaukee adjustment columns are 0 since v6, kept for older readers) |
| `reference/housing_baseline_sensitivity_published.csv` | Five-year totals, Census as published: the same as the baseline since v6 (kept for older readers) |
| `reference/housing_baseline_holdout.csv`, `_window_choice.csv` | The held-out test and its summary |
| `reference/housing_baseline_band.csv`, `_band_wisconsin_v3.csv`, `_band_recent.csv`, `_long_run_ratios.csv` | The range (v4, all states) and the earlier Wisconsin-only ranges, kept as sensitivities |
| `reference/housing_baseline_milwaukee_check.csv` | Development check only, from v5 (city property file); no longer rebuilt or read by the baseline. The TOD menu script still reads it |

Columns use `area_id` (`muni:<10-digit county-subdivision GEOID>`, or `unallocated`), `structure_type` (`1unit`, `2units`, `3_4units`, `5plus`) and `year`. Rebuild with `uv run python scripts/build_housing_baseline.py` after the foundation build. Tests: `tests/test_housing_baseline.py`.

### Owned files (baseline thread, from 2026-11-05)

| Kind | Files |
| --- | --- |
| Doc | `docs/shared/HOUSING_BASELINE.md` |
| Code | `missing_middleware/housing_baseline.py` (allocation, held-out test, projection, fill, range); `scripts/build_housing_baseline.py` (inputs, scaling to the state file, outputs) |
| Held-out-year test | `holdout_scores` and `choose` in the code; results in `reference/housing_baseline_holdout.csv` and `_window_choice.csv` |
| Tests | `tests/test_housing_baseline.py` (12 tests; run with `uv run python -m unittest tests.test_housing_baseline`) |
| Committed data | the `reference/housing_baseline_*.csv` files in the table above |
| Local inputs (git-ignored, on the owner's Mac) | `data/processed/foundation/` (BPS place files, crosswalk, county allocation, areas), `data/raw/census_bps_state/` |

Not owned here: `scripts/run_parking_baseline_models.py` and `reference/parking_baseline_models_*.csv` (parking's no-reform model comparison), and the ADU baseline (`scripts/build_wi_baseline.py`, `reference/wi_baseline_*.csv`), which is a separate ADU-only rate.

**Who reads it.** Parking: `scripts/run_parking_model.py`, `run_parking_mechanism.py`, `build_parking_bundle.py`. TOD: `scripts/run_tod_model.py`, `run_tod_model_menu.py`, `build_tod_bundle.py`, `build_combined_bundle.py` and their tests. ADU and the shared docs use the statewide total (118,148 from version 6; 125,081 in v5, 124,000 before) as the common denominator (`docs/POLICY_SCENARIO_COMPARISON.md`, `docs/MODEL_AND_ASSUMPTIONS.md`, `docs/UNIFORM_DISPLAY_SPEC.md`, `docs/shared/DELIVERABLES_STATUS.md`). Both bundle scripts carry `BASELINE_VERSION = "all-housing baseline v3"`.

**For the TOD scenario:** station-area baselines can be taken as a share of a municipality's row here; the allocation rule within a municipality is TOD's to choose and test.

## Limitations

- **Milwaukee is likely under-counted by Census.** Census shows no units in 3–4 or 5+ unit buildings in 2020, 2023 and 2025. A development check against the city's property file (City of Milwaukee Master Property file, CC BY, data.milwaukee.gov; [MILWAUKEE_MPROP_CHECK.md](MILWAUKEE_MPROP_CHECK.md)) suggests roughly 3,500–4,000 more homes over five years, about 3% of the state total. That is a rough check, not a tested number, and the tool does not use it. Massachusetts found the same kind of Census under-count (about 2,300 homes a year in 2013–2017, often large projects filed under one commercial permit). Other places may under-report too.
- **Flat, not cyclical.** The central assumes 2023–2025 conditions continue. The low end is 0.46 times the central. In 2007–2011, Wisconsin permitted 0.40 times the 3-year average before it, so a repeat of the worst crash on record would land below the range.
- **Assumed splits.** Units in county rows (towns without their own BPS row) and in municipalities that cross county lines are split by one-unit detached homes. That is an assumption, and it matters most for apartments in towns.
- **24 municipality pieces have no BPS row in 2023–2025** (flagged `no_data_in_window`) and are 0. Their permits, if any, are not in the state file either.
- **Conversions and ADUs inside existing buildings are not in BPS**, so this is a baseline of new buildings.

## Decisions

Version 6 (2026-12-11, owner): Census only, kept simple: statewide central = Census state file 2023–2025 average × 5; places scaled to it; no city data, no gap years, no fill, no ACS screen. Central 118,148, range 53,834–208,537.

Both open issues from version 1 were decided on 2026-10-26 (AQ-048): the Milwaukee adjustment (step 3a) and the long-run range (step 6).

Version 5 (2026-12-09, owner): drop the Milwaukee property-file fix; Milwaukee is screened like every other place (steps 3a and 5a). Central 125,081, range 56,993–220,774.

Version 4 (2026-11-05, owner; AQ-078): the range is the all-states range aimed at 90% (step 6). The negative unallocated reconciliation row now scales with the scenario, so the statewide low and high equal the central × the multipliers.
