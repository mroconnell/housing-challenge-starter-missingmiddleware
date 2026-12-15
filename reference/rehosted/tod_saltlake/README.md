# Salt Lake City 2010 TOD station-area inputs: rehosted fallback copy

A small, de-identified copy of the station-area lot tables for `slc_2010`. The TOD station model reads it only when the live sources fail, or on `--use-fallback`.

- **Licence:** Creative Commons Attribution 4.0 International (CC BY 4.0); see `LICENSE` in this folder.
- **Not Apache-2.0:** the repository's Apache-2.0 licence does **not** cover these files.
- **Why a rehost is allowed:** UGRC data license and disclaimer policy (https://gis.utah.gov/documentation/policy/license/, read 2026-12-14): "Unless otherwise stated in a dataset's metadata, UGRC licenses our data and services under a Creative Commons Attribution 4.0 International License." Redistributions "must include credit to UGRC, a link to the CC BY 4.0 license, and a note of any changes made to the data", and the disclaimer "in it's unmodified form".
- **Owner request:** Ryan, 2026-12-14 (rehost the places whose terms allow it). Terms read 2026-12-14.
- **Caveat (Ryan's call):** the zoning layer has no licence field. The copy keeps only a yes/no flag per lot for the city's adopted TSA zones (public law), not the layer's shapes or fields.

## Credit

Data Sources: UGRC SGID (data modified): Utah Housing Unit Inventory (WFRC, MAG, UGRC) and Salt Lake County LIR parcels, licensed CC BY 4.0.

| Dataset | Publisher | URL | Used for |
|---|---|---|---|
| Utah Housing Unit Inventory | WFRC, MAG and UGRC (SGID) | https://services1.arcgis.com/99lidPhWCzftIe9K/arcgis/rest/services/HousingUnitInventory/FeatureServer/0 | new homes, `homes_existing` (events, windows) |
| Salt Lake County LIR parcels | UGRC (SGID), from the Salt Lake County Assessor | https://services1.arcgis.com/99lidPhWCzftIe9K/arcgis/rest/services/Parcels_SaltLake_LIR/FeatureServer/0 | lots, `acres_land` |
| Salt Lake City zoning, 2020 snapshot (TSA zones) | Salt Lake City zoning map, hosted on ArcGIS Online by a consultant (Jacobs) | https://services9.arcgis.com/eNX73FDxjlKFtCtH/arcgis/rest/services/SaltLakeCity_Zoning/FeatureServer/0 | `in_reform_area` (yes/no only) |

Access dates for each fetched file are in that source's `data/raw/.../manifest.json` (not committed).

Other inputs, not under this licence:

- Light rail and streetcar stops: BTS National Transit Map, CC BY 3.0 US. Used for `band` and `group`.
- Census 2024 place boundaries: US Census Bureau, public domain.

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
