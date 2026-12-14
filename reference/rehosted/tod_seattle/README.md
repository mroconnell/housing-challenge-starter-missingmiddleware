# Seattle TOD station-area inputs (Mount Baker 2014, Othello 2012, Roosevelt 2012): rehosted fallback copy

A small, de-identified copy of the station-area lot tables for `seattle_mount_baker_2014`, `seattle_othello_2012` (original places) and `seattle_roosevelt_2012` (post hoc set). The TOD station model reads it only when the live sources fail, or on `--use-fallback`.

- **Licence:** King County terms of use and copyright (King County data), and Open Data Commons PDDL 1.0 (City of Seattle data); see `LICENSE` in this folder.
- **Not Apache-2.0:** the repository's Apache-2.0 licence does **not** cover these files.
- **Why a rehost is allowed:** King County terms of use and copyright (https://kingcounty.gov/services/gis/Maps/terms-of-use.aspx, read 2026-12-14): "you are hereby permitted by King County to copy, distribute, and otherwise use the information with one exception: no one is permitted to sell this information except in accordance with a written agreement with King County." City of Seattle "Current Land Use Zoning Detail" item (dd29065b5d01420e9686570c2b77502b, read 2026-12-14): licence PDDL. Seattle Open Data Policy OD-1, section 1.D: datasets on the portal are available "without registration requirement, license requirement or restrictions on their use".
- **Owner request:** Ryan, 2026-12-14 (rehost the places whose terms allow it). Terms read 2026-12-14.
- **Post hoc case:** Roosevelt 2012 is in the post hoc set only (effect seen before coding).

## Credit

Contains data from King County (Assessor, GIS) and the City of Seattle (OPCD, SDCI; SDCI permits public domain), adapted (derived and de-identified). Not for sale.

| Dataset | Publisher | URL | Used for |
|---|---|---|---|
| Assessor extracts: residential buildings, apartment complexes, condo complexes and units | King County Department of Assessments | https://aqua.kingcounty.gov/extranet/assessor/ | `homes_existing`, new homes (events, windows) |
| Parcels | King County GIS | https://services.arcgis.com/Ej0PsM5Aw677QF1W/arcgis/rest/services/PARCEL_ADDRESS_PUB_AREA_3069/FeatureServer/0 | lots, `acres_land` |
| Current Land Use Zoning Detail (with zoning history) and Station Area Overlay | City of Seattle (OPCD, SDCI) | https://services.arcgis.com/ZOyb2t4B0UYuYNYH/arcgis/rest/services/Current_Land_Use_Zoning_Detail_2/FeatureServer/0 | `in_reform_area` |
| SDCI building permits (76t5-zqzr) | City of Seattle (SDCI), public domain | https://data.seattle.gov/resource/76t5-zqzr.csv | permit year matched to King County records (`permit_year`) |

Access dates for each fetched file are in that source's `data/raw/.../manifest.json` (not committed).

Other inputs, not under this licence:

- Link light rail stops: BTS National Transit Map, CC BY 3.0 US. Used for `band` and `group`.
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
