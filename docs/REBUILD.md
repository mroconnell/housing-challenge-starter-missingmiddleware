# Rebuilding the tool's numbers

This page lists, for each reform in the tool and for the shared baseline, the scripts that rebuild its numbers. It
answers fix 3 of the [reproducibility audit](REPRODUCIBILITY_AUDIT_2026-12-02.md).

There are three levels:

| Level | What you need | What you get |
| --- | --- | --- |
| 1. Run the tool | `bash scripts/setup.sh`, then `bash scripts/run_tool.sh` | The tool, served from the committed bundles. No data, no key. |
| 2. Rebuild bundles from committed files | The same setup | TOD and middle housing bundles, byte-identical. Their inputs are all in `reference/`. ADU needs level 3 (see the README's Gate 5 row). |
| 3. Rebuild from the raw sources | Internet, disk space (roughly 30 GB raw), a free Census API key for some steps | Every committed `reference/` file, then the bundles. |

Run each command from the repo root as `uv run python scripts/<name>` (add `--all-extras` or `--extra ml` where shown).

**Census API key.** Free from https://api.census.gov/data/key_signup.html. Put `CENSUS_API_KEY=...` in `.env` and
run `set -a; source .env; set +a` before the steps marked "key".

**Moving sources.** Some sources are re-issued or replaced over time: Census files, city open-data portals and the
Mobility Database `latest.zip` GTFS copies. Each fetch logs the URL, access date and sha256 in a `_downloads.json` or
`manifest.json` next to the files. A rebuild months later can differ slightly; compare the new checksums with the
logged ones to see which source moved. Mobility Database `latest.zip` files are replaced when an agency publishes a new
schedule, and the dated copies need an account to list, so the GTFS versions used are pinned by their logged sha256
and by the committed tables built from them (`reference/tod_stops.csv`, `reference/tod_stop_table.csv`). Wikidata is
pinned by a committed snapshot (`reference/tod_wikidata_stations.csv`).

## Shared all-housing baseline (v4)

Used by middle housing and TOD as current law. The baseline thread owns these files; this list documents the order only.

| Step | Command | Notes |
| --- | --- | --- |
| 1 | `build_foundation.py` | Census BPS, ACS, PEP and TIGER files (about 270 MB) |
| 2 | `build_housing_baseline.py --fetch` | Adds the BPS state files for 1990–2014 |
| 3 | `fetch_baseline_bakeoff.py` | **key.** 1990 P.L. 94-171 file and decennial housing units |
| 4 | `run_baseline_bakeoff.py --part 1`, then `build_baseline_bakeoff_links.py`, then `run_baseline_bakeoff.py --part 2` | Bake-off ([plan](shared/BASELINE_BAKEOFF_PLAN.md)) |
| 5 | `run_baseline_range.py`, then `--extra ml` `run_baseline_range_similar.py`, then `--extra ml` `run_baseline_range_r4.py` | Range rounds 2–4; round 4 writes `reference/baseline_range_r4_wisconsin.csv` |
| 6 | `build_housing_baseline.py` | Writes `reference/housing_baseline_*.csv`, which the reforms read |

## Middle housing

| Step | Command | Notes |
| --- | --- | --- |
| 1 | `fetch_middle_inputs.py` | Census BPS place files for all regions, 2012–2025, and the 2023 county adjacency file. No key. `--verify` checks files against the logged checksums |
| 2 | `build_foundation.py` | ACS B25024 single-family homes (shared with the baseline) |
| 3 | `build_ca_comparison_data.py` | Fetches HCD APR Table A2 (`data/raw/hcd_apr_a2`) for the California check in Test 1 |
| 4 | `middle_test1_states.py real` | Test 1: writes `reference/middle_test1_*.csv` ([plan](middle/TEST_PLAN_LOCKED.md)) |
| 5 | `run_middle_wisconsin.py` | Wisconsin lines; reads only committed reference files ([plan](middle/WISCONSIN_PLAN_LOCKED.md)) |
| 6 | `build_middle_bundle.py` | The tool bundle |

The comparison-state lists and the first-year and 5–6 unit constants are typed into the scripts on purpose; the
plan documents give their sources.

## TOD (option D, the tool's lines)

Steps 1–7 rebuild the measured effects at the training places. They are long: raw files are about 15 GB, and the
station-area tables alone are 3.4 GB. Steps 8–12 rebuild the lines from committed reference files and take minutes,
except step 9.

| Step | Command | Notes |
| --- | --- | --- |
| 1 | `fetch_tod_transit.py`, then `build_tod_stops.py` | Wisconsin stops (`reference/tod_stops.csv`). Madison Metro GTFS is not used |
| 2 | `fetch_tod_parcels_zoning.py`, then `build_tod_station_areas.py` | Wisconsin lots near stops (`reference/tod_station_areas.csv`) |
| 3 | Training places: `fetch_tod_radius_programs.py <stage>`, `fetch_tod_cases.py`, `fetch_tod_cases_batch2.py`, `--all-extras` `fetch_tod_new_cities.py --city <city>`, `fetch_tod_station_traits.py <stage>`, `fetch_tod_case_documents.py --check-reference` | Parcels, permits, reform maps and traits. Each folder gets a `manifest.json` with URL and sha256. Raw files hold owner and contractor names: keep them local. The Chicago Cook County files are fetched and logged by step 4 (`scripts/station_cases/chicago.py`). `fetch_tod_case_documents.py` fetches Austin's reform map and checks it against the committed copy; `--cited` lists the plan documents that are read for hand-coded facts but whose hosts refuse scripted downloads |
| 4 | `--all-extras` `build_tod_station_lot_table.py --case <case>` for each case (the `--case` choices include the cases defined in `scripts/station_cases/`), then `fix_tod_station_acres.py`, then `--all-extras` `enrich_tod_station_lots.py --all` | Lot tables per place. Applies the hand check (next row) |
| 5 | Hand check: `reference/tod_hand_check_corrections.csv` (committed) | Corrections to every lot with 100+ new homes: wrong counts, duplicates. The builds stop with an error if it is missing. `reference/tod_hand_check_evidence.csv` gives each row's kind of evidence, the full note for rule rows and the source sites. Hand-entered notes (often a street address) stay in the working file `data/processed/tod_station_area/hand_check_big_lots.csv`; `build_tod_hand_check_rules.py` adds the New York and Philadelphia rule rows there and rewrites both committed copies (`--evidence-only` rewrites just the copies). `lot_index` is the lot table's own row number, not a parcel id |
| 6 | `build_tod_stop_table.py`; Wikidata traits from `fetch_tod_wikidata.py --extract` (snapshot committed) | Stop table for the training places (`reference/tod_stop_table.csv`). Trips per hour come from today's agency GTFS (`latest.zip`); no tool number uses them. The Metra and TheBus feeds are not used (terms). Wikidata: `build_tod_stop_extra_traits.py` reads the committed snapshot `reference/tod_wikidata_stations.csv`; `--fetch` gives today's Wikidata instead |
| 7 | `--all-extras` `run_tod_station_model.py` | Measured effect per place and band (`reference/tod_station_area_effects_by_city.csv`) |
| 8 | `build_tod_station_wisconsin.py` | Wisconsin lot acres within ¼ mile (`reference/tod_station_area_wisconsin_versions.csv`). Reads `data/processed/tod_lot_model/wi_lots.parquet`, built by `--all-extras` `run_tod_lot_model_wisconsin.py --stage build`. On the owner's Mac that file was restored from a backup. Rebuild check, 2026-12-04: `--stage build` run fresh into an empty folder from the raw files gave the same 192,957 lots with identical `treated`, `in_reform` and lot groups (the only columns step 8 reads), so the ¼-mile acres do not change. Geometry columns differ only in rounding (lot acres sum 73,421.10 vs 73,421.12; coordinates within 0.0002 m), except the minimum-rectangle width of 344 odd-shaped lots (up to 44 m), from the open-licence geometry code that replaced shapely; no tool line reads that width |
| 9 | `--all-extras` `run_tod_optiond.py --trait-groups lot --k 5` (flags per [OPTION_D_PLAN.md](tod/OPTION_D_PLAN.md)) | Lot model fits behind the "little" comparison scenario. The hidden-place loop takes about 11 hours |
| 10 | `run_tod_causal_edge.py`, `run_tod_causal_line_age.py`, `run_tod_causal_line_age_pretrend.py`; `run_tod_causal_edge_expand.py --part lots`, `--part placebo`, `--part census`, `--part combine` | Edge test and line-age tests ([plan](tod/CAUSAL_FRAMEWORK_PLAN.md)); run with `OMP_NUM_THREADS=1` |
| 11 | `build_tod_optiond_line.py`, then `build_tod_causal_lines.py`, then `export_tod_line_draws.py` | The tool's lines and their bootstrap draws |
| 12 | `build_tod_bundle.py`, then `build_combined_bundle.py` | The tool bundle |

The older Gate 3 chain (`run_tod_model.py` and so on) does not produce the tool's lines.

## ADU

See the README: the "Gate 5 rebuild order" row, then "Build the tool's data bundle". The bundle needs
`data/processed/` from those builds (about 1.7 GB); it cannot be rebuilt from committed files alone. The ADU "where"
view's panel (`build_adu_predictive_panel.py`) needs the Census key. The state comparison counts and their sources are
covered in [docs/adu/DATA_RULES_CHECK.md](adu/DATA_RULES_CHECK.md).
