# San Francisco TOD station-area inputs (Balboa Park 2009, Glen Park 2012): rehosted fallback copy

A small, de-identified copy of the station-area lot tables for `sf_balboa_park_2009`, `sf_glen_park_2012` (post hoc set; primary build, shared-station rule off). The TOD station model reads it only when the live sources fail, or on `--use-fallback`.

- **Licence:** Open Data Commons Public Domain Dedication and License v1.0 (PDDL 1.0); see `LICENSE` in this folder.
- **Not Apache-2.0:** the repository's Apache-2.0 licence does **not** cover these files.
- **Why a rehost is allowed:** DataSF Terms of Use, section IX (https://sf.gov/reports/april-2017/datasf-terms-use, read 2026-12-14): "Except where otherwise stated in the file containing such Data or on the page from which such Data is accessed, including its metadata, Data is made available under the Public Domain Dedication and License v1.0". The datasets used state no other licence (licence field as read is logged in data/raw/tod_cases/sf/manifest.json).
- **Owner request:** Ryan, 2026-12-14 (rehost the places whose terms allow it). Terms read 2026-12-14.
- **Post hoc cases:** both are in the post hoc set only. They are small districts (104 and 55 reform-area lots), so their effects are noisy.

- **Not read by the counted path:** these post hoc cases are built from candidate variant files, so `scripts/run_tod_station_model.py` does not read this copy. Load it with `missing_middleware.tod.rehosted_fallback.load(case)`.

## Credit

Contains data from the City and County of San Francisco, DataSF (PDDL 1.0), adapted (derived and de-identified).

| Dataset | Publisher | URL | Used for |
|---|---|---|---|
| Parcels - Active and Retired (acdm-wktn) | City and County of San Francisco (DataSF) | https://data.sf.gov | lots, `acres_land` |
| Assessor secured roll (wv5m-vpq2) | Office of the Assessor-Recorder (DataSF) | https://data.sf.gov | `homes_existing` |
| Zoning and height district snapshots | SF Planning (DataSF) | https://data.sf.gov | `in_reform_area` |
| Building permits | Department of Building Inspection (DataSF) | https://data.sf.gov | new homes (events, windows) |

Access dates for each fetched file are in that source's `data/raw/.../manifest.json` (not committed).

Other inputs, not under this licence:

- BART and Muni rail stops: BTS National Transit Map, CC BY 3.0 US. Used for `band` and `group`.

## What was removed, and why

The repository never commits raw data, parcel ids, owner names or addresses. So these files are not the fetched files.

- **Parcel numbers, stop ids, the counted table's own lot index:** ids. Replaced by `row`.
- **Row order:** rows are sorted on the kept columns, so a row number says nothing about which parcel it is.
- **Coordinates, exact distance to the stop, block group:** location.
- **Owner names, addresses, permit numbers, project names:** never in the counted tables either.
- **Land use, values, year built, stop names, place traits:** the station model does not read them.
- **AI-helper hand-check rows:** none (owner ruling, 2026-12-11).

## Columns kept

- **Lots** (`lots_<case>.parquet`): `row` (index), `group` (reform or comparison stop), `band` (0-1/4, 1/4-1/2, 1/2-1 mile), `in_reform_area`, `implausible`, `acres_land`, `homes_existing`, `homes_before_win`, `homes_after_win`, and the big-lot check's lot inputs: `r1_not_homes` (R1 flag) and, where R4 runs, `units_now` (property-file unit count).
- **Events** (`events_<case>.parquet`): `lot_index` (the lot's `row`), `homes`, `permit_year`, `completed_year`, `preferred`, `match` where the counted file has it, and `r2_zeroed` where R2 runs (the events R2 zeroed on the counted table; R2 needs lot points, which the copy does not keep).
- Rows, build date, SHA-256 and the source table of each file are in its `.meta.json`. The loader checks the SHA-256.

## How it is used

- `scripts/run_tod_station_model.py` reads these files only on `--use-fallback`, or when this place's counted tables (built from the live fetch) are missing or unreadable.
- Each use prints a `[FALLBACK]` line with this licence and writes a dated `saved copy` row to `reference/fetch_status.csv`.
- Build and load code: `missing_middleware/tod/rehosted_fallback.py`. Rebuild: `uv run --all-extras python -m missing_middleware.tod.rehosted_fallback --build <case>`.
- Checked by `tests/test_tod_rehosted_fallback.py`.
- The copy gives the station model's central only. The fake-stops draw needs the counted tables (stop ids), so a run on copies keeps the last counted fake-stops range, with a dated flag.
- Terms check: `docs/tod/REHOST_TERMS_CHECK_2026-12-14.md` (terms read 2026-12-14).
