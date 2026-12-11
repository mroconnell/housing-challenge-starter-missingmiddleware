# Charlotte 2019 TOD station-area inputs: licensed fallback copy

A small, de-identified copy of the Charlotte 2019 (Petition 2019-102) station-area lot table. The TOD station model reads it only when Charlotte's live sources fail.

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
| `hand_check_charlotte_2019.csv` | 1 row | the hand-check correction the model applies |

**Columns kept (lots):**
- `row`: row number (the parquet index), 0 to 52,618.
- `group`: reform or comparison stop.
- `band`: distance band (0-1/4, 1/4-1/2, 1/2-1 mile).
- `in_reform_area`: lot in the 2019 rezoning (true/false).
- `implausible`: lot left out of the model (true/false).
- `acres_land`: lot acres, land counted once.
- `homes_existing`: homes on the lot before the window.
- `homes_before_win`, `homes_after_win`: new homes in each window.

**Columns kept (events):** `lot_index` (the lot's `row`), `homes`, `permit_year`.

**Columns kept (hand check):** `lot_index` (the lot's `row`), `window`, `class`, `homes_recorded`, `homes_corrected`.

## What was removed, and why

The repository never commits raw data, parcel ids, owner names or addresses. So this copy is not the fetched files.

- **Parcel number** (`lot_key`), **stop id**, the counted table's own lot index: ids. Replaced by `row`.
- **Row order:** the counted table is in parcel-number order. Rows here are sorted on the kept columns instead, so a row number says nothing about which parcel it is.
- **Coordinates** (`x`, `y`), **exact distance to stop** (`dist_m`), **block group** (`bg_geoid`): location.
- **Owner names, addresses, permit numbers, project names:** never in the counted table either.
- **Land use, values, year built, stop names, place traits** (`sld_*`, `v_*`, and others): the station model does not read them.
- **Hand-check rows** of classes the model does not apply (confirmed, plausible).

## How it is used

- `scripts/run_tod_station_model.py` reads this copy for Charlotte when:
  - `--use-fallback` is passed; or
  - the counted tables in `data/processed/tod_station_area/` are missing or unreadable.
- Each use logs a `[FALLBACK]` line with this licence.
- `scripts/fetch_tod_cases.py --city charlotte` and `scripts/build_tod_station_lot_table.py --case charlotte_2019` log the same line on a network, HTTP or missing-file failure.
- Rebuild from the counted tables: `uv run --all-extras python -m missing_middleware.tod.charlotte_fallback --build`.
- Checked by `tests/test_tod_charlotte_fallback.py`.
