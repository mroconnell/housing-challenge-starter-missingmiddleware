# All-housing baseline (shared by the parking and TOD scenarios)

**Ownership (from 2026-11-05, owner's request):** the baseline thread owns all edits to this doc and to the baseline's code, tests and data (listed under "Owned files" below). The parking thread built versions 1–3 and handed them over; other threads propose baseline changes through the coordinator. Any change is flagged for its effect on the ADU, TOD and parking scenarios before it lands.

Written 2026-10-26 by the parking conductor. Status: **version 5 (2026-12-09)**. Version 5 drops the city property-file fix for Milwaukee's apartments (step 3a). Milwaukee is now filled by the same ACS screen as every other under-reporting place (step 5a), so the method needs only Census and ACS data and works in any state (owner, 2026-12-09; check in [MILWAUKEE_MPROP_CHECK.md](MILWAUKEE_MPROP_CHECK.md)). The central rises from 124,000 to 125,081. Version 4 (2026-11-05) changed only the range: it is now a 90% range built from all states' history (owner, 2026-11-05 21:24 UTC; [BASELINE_RANGE_R4_RESULTS.md](BASELINE_RANGE_R4_RESULTS.md)), and the central is unchanged. Version 3 (2026-11-01) fills places whose permits are not reported, or are under-reported by a general ACS screen, with their context class's median rate (owner-approved; audit-revised to a screen, see step 5a). It adds 1,381 homes to the central. Version 2 (2026-10-26): Milwaukee city's apartment permits are now estimated from the city's property file, and the range uses Wisconsin's long-run history. Both are owner decisions P8 and P9 (AQ-048). Version 1 had a central of 118,822 units, which is now the "Census as published" sensitivity.

## What it answers

How many housing units Wisconsin would permit each year in 2027–2031 under current law, by municipality and by building size, with a range. Every reform scenario's addition is measured against it.

**Answer.** Under current law, Wisconsin would permit about 125,000 housing units over 2027–2031 (125,081 exactly), or about 25,000 units per year. The range, which aims at 90%, is 56,993 to 220,774 units over the five years. (Version 4, with the Milwaukee property-file fix: 124,000, range 56,500 to 218,865. Version 3's 80% range from Wisconsin's own history: 65,250 to 177,672.) For comparison, Census published 117,405 units for Wisconsin over 2021–2025. That count misses Milwaukee apartments in 2023 and 2025, when Milwaukee reported zero, so it is a floor.

| Building size | 2027–2031 low | 2027–2031 central | 2027–2031 high | 2021–2025 permitted (Census as published) |
| --- | ---: | ---: | ---: | ---: |
| 1 unit | 29,202 | 64,090 | 113,120 | 62,600 |
| 2 units | 3,626 | 7,958 | 14,046 | 7,768 |
| 3–4 units | 315 | 691 | 1,220 | 651 |
| 5+ units | 23,850 | 52,343 | 92,388 | 46,386 |
| All | 56,993 | 125,081 | 220,774 | 117,405 |

Columns may not add exactly because of rounding. All figures are housing units authorized by building permits (at permit issuance), the same milestone as the ADU scenario. Source: `reference/housing_baseline_statewide_by_year.csv`.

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
3. **Missing reports are missing, not zero.** BPS shows Milwaukee city with 0 units in 3–4 and 5+ unit buildings in 2020, 2023 and 2025, despite documented apartment construction (foundation quality finding 1, [FOUNDATION.md](../gate2/FOUNDATION.md)). Those cells are null here. They are skipped when averaging and when scoring the projection tests. Milwaukee's 1-unit and 2-unit counts are kept. The published state total, which contains Milwaukee's zeros, is kept as published, and the reconciliation is made against it before step 3a.
3a. **Milwaukee's apartments: no special fix (version 5).** Versions 2–4 replaced Milwaukee's 3–4 and 5+ unit series with homes by year built in the city's property file (MPROP), shifted one year. A lot-by-lot check against the city's permits ([MILWAUKEE_MPROP_CHECK.md](MILWAUKEE_MPROP_CHECK.md)) found that the fix also counted parking stalls, hotel rooms and storage units, one building twice, duplex lots and three conversions. A cleaned version moved the central by less than 1%. The owner chose the method with fewer assumptions that works in any state: Milwaukee's Census gaps stay null, and Milwaukee is filled by the general ACS screen (step 5a).
   - The old fix is kept as a sensitivity (`reference/housing_baseline_sensitivity_mprop.csv`, built with `--mprop-sensitivity`): 124,000 over 2027–2031.
   - The sensitivity case "Census as published" (`reference/housing_baseline_sensitivity_published.csv`, built with `--published`) applies no screen and gives 119,379.
4. **Choose the projection by a held-out-year test.** Each candidate predicts each municipality's average annual units by building size over the next up to five years, using only data up to an origin year (origins 2019, 2020, 2021 and 2022, scored on 2020–2025). The candidates were a flat average of the last 1, 2, 3, 4 or 5 years, and the same 3- or 5-year level scaled by the state's straight-line trend (fitted over 5 years or over all years). The score is the municipality-level error per unit permitted, over all building sizes. **The flat average of the last three years (2023–2025) predicted best.** Its error was 0.544 units of error per unit permitted, against 0.545 to 0.598 for the other multi-year candidates and 0.626 for the last year alone (version 5; with the old Milwaukee fix it was 0.526). The trend candidates did worse because past trends did not persist. Source: `reference/housing_baseline_window_choice.csv` and `reference/housing_baseline_holdout.csv`.
5. **Projection.** Each municipality and building size is held flat at its 2023–2025 average for 2026 (a bridge year, shown but not in five-year totals) and 2027–2031.
5a. **Places not reported, or under-reported (version 3, owner-approved 2026-11-01; screen per audit).** These places get the median current-law rate of their context class, in permits per 1,000 ACS homes per year over places with data (about 4.6 urban since version 5, 3.9 before, 7.0 suburban, 8.0 rural, 3.0 small community). It is split by building size in the class's own proportions, with the same long-run band (`housing_baseline.impute_missing`).
   - **Not reported** (no permit data in 2023–2025; FOUNDATION.md finding 3, "not reported, never zero"): Caledonia village, Lake Hallie village, Clayton town, Yorkville village, Forest town, Westfield village, Wauzeka town, Fairchild village, Genoa village, Melvina village and Mount Sterling village.
   - **Under-reported, by a screen run on every place:** Census permits for 2019–2023 below the ACS lower 90% bound of homes built 2020 or later (B25034, ACS 2020–2024). The ACS also counts conversions and some homes permitted before 2019, so a flag means a large gap. Flagged places take the largest of their own projection, the class rate, and the ACS lower-bound pace (the lower bound ÷ 4.5 years a year; conservative, because the pooled ACS "built 2020 or later" covers only about 2.5–3 years of completions on average, so dividing by 4.5 gives a low pace). The flag shows their own count is a lower bound, so this is evidence, not a floor. The screen runs on the adjusted series, so Milwaukee is not flagged and its central is unchanged. Flagged (ACS ± margin, against permits):
     - Milwaukee (version 5) 1,270 ± 319 against 782 (Census as published, gaps skipped), now 5,945 over 2027–2031, about 1,189 a year at the urban class rate;
     - Wauwatosa 310 ± 173 against 60, now 540 over 2027–2031 (its 2015–2017 pace was about 290 a year; the imputed pace is about 108 a year);
     - Superior 126 ± 56 against 47 (293);
     - Springdale town 105 ± 50 against 30 (61);
     - Neillsville, Marshfield (piece), Butler village, Maple Bluff, Park Falls and Dorchester (small);
     - Whitestown town 61 ± 35 against 24 (29); Neillsville 19 and the Marshfield piece 17 now meet their ACS lower bounds.
     - Shorewood (29 ± 35 against 83), Cudahy (0 ± 16 against 7), Greendale (14 ± 26 against 6) and South Milwaukee (72 ± 74 against 10) are not flagged.
   - **Effect:** the central rose from 122,619 to 124,000 (+1,381) in version 3. In version 5, dropping the Milwaukee fix and screening Milwaukee raises it to 125,081 (+1,081: Milwaukee +967, and Wauwatosa +73 and Superior +40 because Milwaukee left the urban peers, which raised the urban median).
   - **"Census as published":** applies the not-reported fill only, giving 119,379. The screen is a correction, while filling places that sent no report is not.
6. **Range: 90%, from all states' history (version 4).** The same flat 3-year rule was replayed for every state and every start year 1992–2020, comparing each five-year forecast with what was actually permitted. The low and high multipliers, 0.4556 and 1.7650 times the central, are the quantile pair calibrated to hold 90% of held-out states' outcomes when each state was left out in turn (method A, round 4). One pair is applied to every building size and every place, so sizes and places move together. **Track record:** the range held Wisconsin's actual five-year total in 12 of 12 checks for forecasts made in 2009–2020, and 88.3% of checks in the other 50 states (a window chosen after the results). That is short of 90% but within noise (bootstrap 76.8–98.3%). It missed all four forecasts made in 2005–2008, during the run-up to the crash, as every method tested did. **Only the statewide five-year total was tested.** The per-size and per-place ranges use the same multiplier pair and are not calibrated on their own; 5+ unit buildings likely swing more than the total. Source: `reference/housing_baseline_band.csv`; the testing is in `docs/shared/BASELINE_BAKEOFF_RESULTS.md` and `BASELINE_RANGE_*_RESULTS.md`.
   - **Version 3's range, kept as a sensitivity** (`reference/housing_baseline_band_wisconsin_v3.csv`). For every year from 1992 to 2020, the 3-year state average was compared with what Wisconsin actually permitted in the next five years (29 five-year periods per building size). The low and high cases use the 10th and 90th percentile of those outcomes, by building size: 0.49 and 1.29 times the central for 1-unit buildings, 0.39 and 1.91 for 2 units, 0.30 and 1.20 for 3–4 units, and 0.59 and 1.53 for 5+ units. The worst five-year period on record was 2007–2011, when Wisconsin permitted 0.40 times as many units as the 3-year average before it. Source: `reference/housing_baseline_band_wisconsin_v3.csv`, `reference/housing_baseline_long_run_ratios.csv`. It was an 80% range, and it held only 6 of 12 Wisconsin checks for 2009–2020 out of sample.
   - The low and high cases apply the same multiplier to every municipality, so building sizes and places move together; the statewide low and high are their sums and are not independent.
   - A narrower range from the recent held-out test alone is kept as a sensitivity (`reference/housing_baseline_band_recent.csv`). In all four recent tests the flat average under-predicted every building size except 3–4 units, because permits rose over 2015–2025, so that range runs almost only upward (1.00 to 1.46 times central for 5+ units).

## Where the baseline sits

Multifamily permits are concentrated. Ten municipalities hold 29,427 of the 52,343 units projected in 5+ unit buildings over 2027–2031 (56%). Madison alone is projected at 13,182 units in 5+ unit buildings over five years, and Milwaukee at 4,830. The other eight are Eau Claire (2,302), DeForest (1,632), Fitchburg (1,603), Glendale (1,415), Middleton (1,248), West Allis (1,108), Green Bay (1,075) and Grand Chute town (1,032). Source: `reference/housing_baseline_by_area.csv`.

## Files

| File | What it holds |
| --- | --- |
| `reference/housing_baseline_history.csv` | Municipality piece × year, 2015–2025: units by building size, all units, how each value was allocated |
| `reference/housing_baseline_by_area.csv` | Municipality piece × building size: name, county, context, ACS housing units, method, annual and five-year low/central/high, flag for no data in the window |
| `reference/housing_baseline_by_county.csv` | County × building size: the same, summed |
| `reference/housing_baseline_statewide_by_year.csv` | State × year × building size (and all): observed 2015–2025, projected 2026–2031 |
| `reference/housing_baseline_reconciliation.csv` | Year × building size: published state, allocated, unallocated, check, Milwaukee adjustment, adjusted state |
| `reference/housing_baseline_sensitivity_published.csv` | Five-year totals with Census as published (no screen) |
| `reference/housing_baseline_sensitivity_mprop.csv` | Five-year totals with the retired Milwaukee property-file fix (v4) |
| `reference/housing_baseline_holdout.csv`, `_window_choice.csv` | The held-out test and its summary |
| `reference/housing_baseline_band.csv`, `_band_wisconsin_v3.csv`, `_band_recent.csv`, `_long_run_ratios.csv` | The range (v4, all states) and the earlier Wisconsin-only ranges, kept as sensitivities |
| `reference/housing_baseline_milwaukee_check.csv` | Milwaukee's BPS units against the city's property file, by year built (not shifted) |

Columns use `area_id` (`muni:<10-digit county-subdivision GEOID>`, or `unallocated`), `structure_type` (`1unit`, `2units`, `3_4units`, `5plus`) and `year`. Rebuild with `uv run python scripts/build_housing_baseline.py` after the foundation build. Tests: `tests/test_housing_baseline.py`.

### Owned files (baseline thread, from 2026-11-05)

| Kind | Files |
| --- | --- |
| Doc | `docs/shared/HOUSING_BASELINE.md` |
| Code | `missing_middleware/housing_baseline.py` (allocation, held-out test, projection, fill, range); `scripts/build_housing_baseline.py` (inputs, Milwaukee MPROP fix, ACS screen, outputs) |
| Held-out-year test | `holdout_scores` and `choose` in the code; results in `reference/housing_baseline_holdout.csv` and `_window_choice.csv` |
| Tests | `tests/test_housing_baseline.py` (12 tests; run with `uv run python -m unittest tests.test_housing_baseline`) |
| Committed data | the 14 `reference/housing_baseline_*.csv` files: the 13 in the table above plus `_acs_screen.csv` |
| Local inputs (git-ignored, on the owner's Mac) | `data/processed/foundation/` (BPS place files, crosswalk, county allocation, areas), `data/raw/census_bps_state/`, `data/raw/milwaukee_mprop/mprop.csv` |

Not owned here: `scripts/run_parking_baseline_models.py` and `reference/parking_baseline_models_*.csv` (parking's no-reform model comparison), and the ADU baseline (`scripts/build_wi_baseline.py`, `reference/wi_baseline_*.csv`), which is a separate ADU-only rate.

**Who reads it.** Parking: `scripts/run_parking_model.py`, `run_parking_mechanism.py`, `build_parking_bundle.py`. TOD: `scripts/run_tod_model.py`, `run_tod_model_menu.py`, `build_tod_bundle.py`, `build_combined_bundle.py` and their tests. ADU and the shared docs use the statewide total (125,081 from version 5; 124,000 before) as the common denominator (`docs/POLICY_SCENARIO_COMPARISON.md`, `docs/MODEL_AND_ASSUMPTIONS.md`, `docs/UNIFORM_DISPLAY_SPEC.md`, `docs/shared/DELIVERABLES_STATUS.md`). Both bundle scripts carry `BASELINE_VERSION = "all-housing baseline v3"`.

**For the TOD scenario:** station-area baselines can be taken as a share of a municipality's row here; the allocation rule within a municipality is TOD's to choose and test.

## Limitations

- **Milwaukee is filled at the urban class rate.** Its Census counts miss apartments, so the screen gives it the median urban rate (about 4.6 homes a year per 1,000 existing homes) for every building size, including houses and duplexes, where its own Census counts were lower. The city property file gives a similar apartment pace (832–1,048 homes a year in 5+ unit buildings, against 966 here). Other cities could have BPS gaps the screen does not catch.
- **Flat, not cyclical.** The central assumes 2023–2025 conditions continue. The low end is 0.46 times the central (56,993 of 125,081 units). In 2007–2011, Wisconsin permitted 0.40 times the 3-year average before it, so a repeat of the worst crash on record would land below the range.
- **Other places may under-report to Census.** Since version 3, places this screen flags are raised by the step 5a rule; places it does not flag are not checked further. A screen compares homes built in 2020 or later (ACS 2020–2024) with permits for 2019–2023 (`reference/housing_baseline_acs_screen.csv`). ACS counts finished homes and lags permits, so it should normally show fewer. Three places show more by more than the survey's margin of error:
  - Wauwatosa: 310 ± 173 homes built, against 60 permitted;
  - Superior: 126 ± 56, against 47;
  - Springdale town: 105 ± 50, against 30.

  Wauwatosa reported 12 months every year, but shows no units in 5+ unit buildings in 2021–2025, after 336 in 2015. It is likely under-counted like Milwaukee. There is no open property file to correct it from, so in version 3 it, Superior and Springdale take the step 5a rule rather than a Milwaukee-style correction. South Milwaukee, Greenfield and Cudahy are not flagged: their ACS counts are as low as their permits.
- **Assumed splits.** Units in county rows (towns without their own BPS row) and in municipalities that cross county lines are split by one-unit detached homes. That is an assumption, and it matters most for apartments in towns.
- **24 municipality pieces have no BPS row in 2023–2025** (flagged `no_data_in_window`). Since version 3, the 11 with homes take their class rate (step 5a). The other 13 have no ACS homes (12 "county subdivisions not defined" pieces and the Eau Claire County piece of Lake Hallie village) and stay at 0.
- **Conversions and ADUs inside existing buildings are not in BPS**, so this is a baseline of new buildings.

## Decisions

Both open issues from version 1 were decided on 2026-10-26 (AQ-048): the Milwaukee adjustment (step 3a) and the long-run range (step 6).

Version 5 (2026-12-09, owner): drop the Milwaukee property-file fix; Milwaukee is screened like every other place (steps 3a and 5a). Central 125,081, range 56,993–220,774.

Version 4 (2026-11-05, owner; AQ-078): the range is the all-states range aimed at 90% (step 6). The negative unallocated reconciliation row now scales with the scenario, so the statewide low and high equal the central × the multipliers.
