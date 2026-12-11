# Charlotte 2019 TOD station-area inputs: licensed fallback copy

A small, de-identified copy of the Charlotte 2019 (Petition 2019-102) station-area lot table. The TOD station model reads it only when Charlotte's live sources fail.

- **Clean checkout:** a fresh clone has no `data/processed/` tables. So the station model uses this copy for Charlotte until the full rebuild (live fetch, then `build_tod_station_lot_table.py --case charlotte_2019`) has run. Each such run is flagged (see "How it is used").
  - The copy covers Charlotte only. The other places' tables, and the window table `scripts/station_cases/cluster_north.py` reads when imported (`data/processed/tod_lot_model/lots_rebuilt_halfmile.parquet`), still come from the rebuild.
- **Rebuilt 2026-12-11** for the scripted big-lot check (R1–R4). The AI-helper hand-check row is no longer in the copy.
- **Licence:** CC BY-NC-SA 4.0 ([legal code](https://creativecommons.org/licenses/by-nc-sa/4.0/legalcode)); see `LICENSE` in this folder.
- **Not Apache-2.0:** the repository's Apache-2.0 licence does **not** cover these files.
- **Approval:** owner (Ryan), 2026-12-11, under the audit's conditions (`audit/noncommercial_licence_check_2026-12-11.md`).

## Credit

Contains data from the City of Charlotte and Mecklenburg County GIS, adapted (derived and de-identified). Licensed CC BY-NC-SA 4.0.

| Dataset | Publisher | URL | Accessed | Used for |
|---|---|---|---|---|
| Rezoning History (Petition 2019-102) | City of Charlotte | https://gis.charlottenc.gov/arcgis/rest/services/PLN/RezoningHistory/MapServer/0 | 2026-10-26 | `in_reform_area` |
| All Parcel Data (land use only) | City of Charlotte | https://gis.charlottenc.gov/arcgis/rest/services/PLN/AllParcelData/MapServer/0 | 2026-10-26 | `in_reform_area` (lots in the petition) |
| Building Permit Locations | Mecklenburg County, via City of Charlotte ArcGIS Hub (item 645eba06f0af44e5ac5d40ffc69d81e6) | https://hub.arcgis.com/api/v3/datasets/645eba06f0af44e5ac5d40ffc69d81e6_0/downloads/data?format=csv&spatialRefId=2264&where=1%3D1 | 2026-10-26 | new homes by year (events, windows) |
| Parcels, Mecklenburg County | Mecklenburg County GIS, via NC OneMap | https://services.nconemap.gov/secure/rest/services/NC1Map_Parcels/FeatureServer/1 | 2026-11-01 | lots, `acres_land`, `homes_existing` weights |

Other inputs, not under this licence:

- CATS rail stops: BTS National Transit Map, CC BY 3.0 US (accessed 2026-10-26). Used for `band` and `group`.
- 2010 Census block housing counts: US Census Bureau, public domain. Used for `homes_existing`.

## Files

Sizes and SHA-256 are in each file's `.meta.json`. The loader checks them.

| File | Rows | Contents |
|---|---|---|
| `lots_charlotte_2019.parquet` | 52,619 lots | one row per lot within 1 mile of a kept stop |
| `events_charlotte_2019.parquet` | 16,018 permits | new-home permits placed on a lot, 2000 on |

**Columns kept (lots):**
- `row`: row number (the parquet index), 0 to 52,618.
- `group`: reform or comparison stop.
- `band`: distance band (0-1/4, 1/4-1/2, 1/2-1 mile).
- `in_reform_area`: lot in the 2019 rezoning (true/false).
- `implausible`: lot left out of the model (true/false).
- `acres_land`: lot acres, land counted once.
- `homes_existing`: homes on the lot before the window.
- `homes_before_win`, `homes_after_win`: new homes in each window.
- `r1_not_homes`: the big-lot check's rule R1 flag (true/false), from the lot's land use and the cited code list (`reference/tod_r1_not_homes_codes.csv`). The land use itself is not kept. Mecklenburg's code list is empty for now (no code dictionary could be reached), so every lot is false and R1 does not run, on the copy or on the counted tables.

**Columns kept (events):** `lot_index` (the lot's `row`), `homes`, `permit_year`.

**Big-lot check on the copy:** the station model runs the scripted rules R1–R4 (`missing_middleware/tod/big_lot_check.py`) on these files exactly as on the counted tables. R3 (re-issued permit) reads the events. R2 and R4 do not run for Charlotte either way: permits only, and no property-file unit count. `tests/test_tod_charlotte_fallback.py` checks that both copies give the same corrections and rule log.

## What was removed, and why

The repository never commits raw data, parcel ids, owner names or addresses. So this copy is not the fetched files.

- **Parcel number** (`lot_key`), **stop id**, the counted table's own lot index: ids. Replaced by `row`.
- **Row order:** the counted table is in parcel-number order. Rows here are sorted on the kept columns instead, so a row number says nothing about which parcel it is.
- **Coordinates** (`x`, `y`), **exact distance to stop** (`dist_m`), **block group** (`bg_geoid`): location.
- **Owner names, addresses, permit numbers, project names:** never in the counted table either.
- **Land use, values, year built, stop names, place traits** (`sld_*`, `v_*`, and others): the station model does not read them.
- **Hand-check rows:** none. The AI-helper labels are not used in counted results (owner ruling, 2026-12-11).

## How it is used

- `scripts/run_tod_station_model.py` reads this copy for Charlotte when:
  - `--use-fallback` is passed; or
  - the counted tables in `data/processed/tod_station_area/` are missing or unreadable.
- Each use logs a `[FALLBACK]` line with this licence.
- Each use also writes a dated row to `reference/fetch_status.csv` (status `saved copy`, with this copy's date). The tool's on-screen flag is to read that file; it is not built yet.
- `scripts/fetch_tod_cases.py --city charlotte` and `scripts/build_tod_station_lot_table.py --case charlotte_2019` log the same line, and write the same status row, on a network, HTTP or missing-file failure.
- `scripts/run_tod_lot_model.py` goes through the same check. It is **not on the counted path**. It cannot read this copy, which lacks its lot traits. So a failed Charlotte build stops its collect stages, with status `left out`.
- Rebuild from the counted tables: `uv run --all-extras python -m missing_middleware.tod.charlotte_fallback --build`.
- Checked by `tests/test_tod_charlotte_fallback.py`.
