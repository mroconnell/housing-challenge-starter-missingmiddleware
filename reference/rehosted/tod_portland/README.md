# Portland 2020 TOD station-area inputs: rehosted fallback copy

A small, de-identified copy of the station-area lot tables for `portland_2020`. The TOD station model reads it only when the live sources fail, or on `--use-fallback`.

- **Licence:** Open Data Commons Public Domain Dedication and License v1.0 (PDDL 1.0); see `LICENSE` in this folder.
- **Not Apache-2.0:** the repository's Apache-2.0 licence does **not** cover these files.
- **Why a rehost is allowed:** City of Portland Terms of Use for Open Data, section VI (https://www.portlandmaps.com/bps/arpa/tos.pdf, read 2026-12-14): "Except where otherwise stated in the file containing such Data or on the page from which such Data is accessed, including its metadata, Data on the PortlandMaps Open Data website are made available under the Public Domain Dedication and License v1.0". The layers used state no other licence.
- **Owner request:** Ryan, 2026-12-14 (rehost the places whose terms allow it). Terms read 2026-12-14.


## Credit

Contains data from the City of Portland, PortlandMaps Open Data (PDDL 1.0), adapted (derived and de-identified).

| Dataset | Publisher | URL | Used for |
|---|---|---|---|
| Better Housing by Design zone changes | City of Portland (BPS) | https://www.portlandmaps.com/arcgis/rest/services/Public/BPS_Planning_Projects/MapServer/10 | `in_reform_area` |
| Taxlots | City of Portland (PortlandMaps) | https://www.portlandmaps.com/arcgis/rest/services/Public/Taxlots/MapServer/0 | lots, `acres_land`, `units_now` |
| BDS residential and commercial permits | City of Portland (BDS) | https://www.portlandmaps.com/arcgis/rest/services/Public/BDS_Permit/MapServer/5 and /2 | new homes (events, windows) |
| MAX and streetcar stops | City of Portland (PortlandMaps) | https://www.portlandmaps.com/arcgis/rest/services/Public/Transit/MapServer/2 and /3 | `band`, `group` |

Access dates for each fetched file are in that source's `data/raw/.../manifest.json` (not committed).

Other inputs, not under this licence:

- 2010 Census block housing counts and 2024 place boundaries: US Census Bureau, public domain. Used for `homes_existing`.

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
