# ADU: every model input fetched by script (2026-12-11)

Ryan's rule (2026-12-11): "The model and tool cannot depend on data that is not fetched programatically".

## What changed

- The comparison-state counts, reporting shares, Seattle series and two count adjustments were typed into the code. Now scripts download the source files and read the numbers from them.
- One command does it: `uv run --all-extras python scripts/build_state_series.py --fetch`. Without `--fetch` it reads the files already on disk.
- It writes three tables the model reads:
  - `reference/statewide_series_counts.csv`: each count, its file and the file's SHA-256.
  - `reference/statewide_series_coverage.csv`: reporting shares.
  - `reference/adu_count_adjustments.csv`: the vacant-lot and Minneapolis duplex shares.
- Raw files stay out of git (`data/raw/`). Each download is logged in its folder's `_downloads.json`.

## Each source

| Source | Fetch and parse code | Reproduces the typed values? |
| --- | --- | --- |
| Washington OFM permits workbook (3 series, 2011–2026) | `comparison/wa_ofm.py` | Yes, all 38 counts. Fresh file byte-identical |
| Oregon DLCD HB 4006 summaries (32-city panel, 2018–2022) | `comparison/or_dlcd.py` | Yes: 166, 289, 357, 333, 335 |
| Rhode Island EOH ADU reports 2025 and 2026 | `comparison/ri_eoh.py` | Yes: counts 62, 53, 71, 163, 262; shares 0.8704, 0.8704, 0.8099 |
| Maine MOCA 2025 summary | `comparison/me_ut_fetch.py` | Count yes (516). Share 0.733, typed as 0.73 |
| Utah DWS MIH reports 2023–2025 | `comparison/me_ut_fetch.py` | Yes: 903, 836, 1,013; shares 0.7951, 0.8031, 0.8042 |
| Massachusetts EOHLC tracker CSV | `comparison/ma_eohlc.py` | Yes: 1,230 in 294 towns; share 0.8090 |
| Seattle OPCD 2024 ADU report, Exhibit 10 | `comparison/seattle_opcd.py` | Yes, every year |
| Census 2020 place codes | `comparison/census_place_codes.py` | Yes, all 12 files identical |
| Portland, Denver, Minneapolis demolition and permit data | `comparison/city_demolitions_fetch.py` | Vacant-lot share unchanged (0.049) |

- **Massachusetts.** mass.gov still answers HTTP 403 to scripts. The build tries the official URL first. On a refusal it reads the rehosted copy in `reference/rehosted/ma/`, checked against its recorded SHA-256 (owner decision 2026-12-10).
- **Maine and Utah.** They are fetched live from the official hosts. The stop-gap rehosted copies were removed from the repo (owner, 2026-12-11: no permission to redistribute). Only their SHA-256 checksums stay, in `reference/source_checksums/`, and each download and the Utah extracts are checked against them.
- **Massachusetts decision.** Ryan, 2026-12-11: keep Massachusetts on the rehosted copy. The terms that allow redistribution still need quoting (audit follow-up).

## Two inputs moved

| Input | Was | Now | Why |
| --- | ---: | ---: | --- |
| Maine reporting share (share of people in the 182 reporting towns) | 0.73 | 0.733 | The report's own figure, read by script |
| Minneapolis duplex-lot share (counted ADUs on a two-family lot, 2021–2025) | 0.127 (9 of 71) | 0.151 (11 of 73) | A fixed rule replacing a text reading: two-family (TFD) occupancy in the city's permit data. No scripted rule reproduces the old 9 of 71 |

## Effect on the results (extra ADU permits in Wisconsin, Years 1–5)

| Number | Before | After |
| --- | ---: | ---: |
| 90% range | 7,877 to 14,712 | 7,885 to 14,679 |
| Typical adoption (central) | 10,765 | 10,758 |
| Like OR & RI (lower) | 6,330 | 6,330 |
| Like CA | 21,535 | 21,517 |
| Median path of the statewide-law states | 8,760 | 8,760 |
| Current-law baseline | 793 | 793 |
| Root mean square log miss, 6 held-out states | 0.155 | 0.154 |

- The lower factor moved from 0.6158 to 0.6161; the ramps were refit.
- **If Massachusetts were left out** (5 test states): typical 11,048, range 7,842 to 15,565.

## Side study fixed on the way

- The Madison-like side study read Oregon's DLCD tables with a whitespace split. That misread rows with blank cells (2022 Coos Bay: 8, true 2).
- It now uses `or_dlcd.parse_pdf`, which reads by column position. Its Rhode Island town counts now come from the EOH reports.
- Only the Minneapolis rows of `madison_like_new_house_lot_by_year.csv` moved, from the fresh permit download. The vacant-lot median is unchanged.

## When a source updates (audit follow-up, 2026-12-11)

- Each build compares the fetched values with the committed tables before writing them.
- New values are taken, never silently: every difference goes to `reference/statewide_series_fetch_status.csv` (previous, current, status) and is printed as a warning. Today all 63 values are unchanged.

## When a file can't be fetched or read (audit, 2026-12-11)

- **Download fails (network or HTTP error):** the build warns and reads the copy already on disk. Massachusetts falls back to its rehosted copy. A clean checkout with no copy on disk then fails that state's checks.
- **A state fails its checks:** the build stops and names the state and the check that failed.
- **`--omit-failed-states`:** the build leaves that state out of the model instead. It prints the omission and records it in `reference/statewide_series_omitted.csv`.
- This differs from the fallback order Ryan approved earlier (fetch, then rehost, then development only). Stopping is the default because leaving out a test state changes what the model is tested on.

## Tests

- New: `tests/test_wa_ofm.py`, `test_or_dlcd.py`, `test_ri_eoh.py`, `test_me_ut_fetch.py`, `test_seattle_opcd.py`.
- Updated expected numbers in the engine, bundle and site tests. `bash scripts/test.sh` and all 329 site tests pass.
