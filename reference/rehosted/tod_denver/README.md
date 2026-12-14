# Denver 2018 TOD station-area inputs: rehosted fallback copy

A small, de-identified copy of the station-area lot tables for `denver_2018`. The TOD station model reads it only when the live sources fail, or on `--use-fallback`.

- **Licence:** Creative Commons Attribution 3.0 Unported (CC BY 3.0); see `LICENSE` in this folder.
- **Not Apache-2.0:** the repository's Apache-2.0 licence does **not** cover these files.
- **Why a rehost is allowed:** Denver Open Data Catalog (https://denvergov.org/opendata/termsofuse, read 2026-12-14): "You are free to copy, distribute, transmit and adapt the data, as long as you credit the 'City of Denver Open Data Catalog' and clearly indicate the license terms of this work (CC BY 3.0)."
- **Owner request:** Ryan, 2026-12-14 (rehost the places whose terms allow it). Terms read 2026-12-14.


## Credit

Contains data from the City of Denver Open Data Catalog, licensed CC BY 3.0, adapted (derived and de-identified).

| Dataset | Publisher | URL | Used for |
|---|---|---|---|
| Zone map amendments (ORD_YEAR 2018) | City and County of Denver | https://services1.arcgis.com/zdB7qR0BtYrg0Xpl/ArcGIS/rest/services/ODC_ZONE_MAPAMENDMENTS_A/FeatureServer/356 | `in_reform_area` |
| Parcels | City and County of Denver | https://services1.arcgis.com/zdB7qR0BtYrg0Xpl/ArcGIS/rest/services/ODC_PROP_PARCELS_A/FeatureServer/245 | lots, `acres_land`, `homes_existing`, `units_now` |
| Residential and commercial construction permits | City and County of Denver | https://services1.arcgis.com/zdB7qR0BtYrg0Xpl/ArcGIS/rest/services/ODC_DEV_RESIDENTIALCONSTPERMIT_P/FeatureServer/316 and .../ODC_DEV_COMMERCIALCONSTPERMIT_P/FeatureServer/317 | new homes (events, windows) |
| Rail transit stations | City and County of Denver | https://services1.arcgis.com/zdB7qR0BtYrg0Xpl/ArcGIS/rest/services/ODC_TRANS_RAILTRANSITSTATIONS_P/FeatureServer/212 | `band`, `group` |

Access dates for each fetched file are in that source's `data/raw/.../manifest.json` (not committed).

Other inputs, not under this licence:

- Census 2024 place boundaries: US Census Bureau, public domain. Used to keep lots inside Denver.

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
