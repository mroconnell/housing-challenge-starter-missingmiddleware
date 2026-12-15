# Reproducibility and data-access audit (2026-12-02)

Ryan's question (2026-12-02): "Will somebody be able to run this on a new computer, or are we basing part of our model on data that won't be accessible by script?"

**Scope.** This covers the live tool: ADU, middle housing and TOD, plus the shared all-housing baseline. Parking is off the tool and is left out.

**How it was checked.**
- Read-only. Nothing was downloaded, and no code or data changed.
- The committed repo (commit `7f549160`) was cloned into a temporary folder with no `data/raw` or `data/processed`. The bundle and model scripts were then run there, offline.
- The ADU sources were checked today by the ADU thread in [docs/adu/DATA_RULES_CHECK.md](adu/DATA_RULES_CHECK.md). This audit summarises that check and does not redo it.

## Short answer

| Question | Answer |
| --- | --- |
| (a) Can someone on a new computer run and view the tool? | **Yes.** Run `bash scripts/setup.sh`, then `bash scripts/run_tool.sh`. This serves the committed bundles. Setup needs internet for Python and npm packages, but no data and no key. The Pages workflow also publishes the tool. |
| (b) Can they rebuild the tool's bundles from committed files? | **TOD and middle housing: yes,** byte for byte (tested). **ADU: no.** Its bundle builder needs 11 local files in `data/processed/` and `data/raw/`. `run_tool.sh` then falls back to the committed ADU bundle. |
| (c) Can they rebuild everything from the raw sources by script? | **Not fully.** Most inputs are fetched by script from public sources. The gaps are below: hand-coded or hand-typed inputs, a TOD correction file that exists only on Ryan's Mac, sites that block scripts, and rebuild steps nobody has written down. |

The model does **not** rest on paid or login-only data. The weak spots are files that are not stored in the repo or can't be fetched by script.

## 1. What the rules say

| Source | Rule (quoted briefly) |
| --- | --- |
| Handbook PDF, p. 4, "Embedding data" | Submissions must not include large source datasets. Instead, they "must include an automated data acquisition process that retrieves all required datasets from their authoritative source and reproduces the analysis environment with minimal manual intervention." |
| Handbook PDF, p. 4, "Provenance" | "Document every dataset's source, version, access date, license, cleaning steps, and known limitations" |
| Handbook PDF, p. 4, "Sensitive and restricted data" | Do not use sensitive, confidential, restricted-use or personally identifiable data. |
| Handbook PDF, p. 4 | "You are solely responsible for complying with any and all license terms" |
| Handbook PDF, p. 2, "What to Avoid" | Paid licences, proprietary APIs and closed dependencies are allowed only if there is "a clear path to continued access" and the data is free to end users. |
| Handbook PDF, p. 5, FAQ | Paid or proprietary data is allowed "if there is a clear path to continued free access for end users", and it must be disclosed. |
| Handbook PDF, p. 1, rule 4; p. 6, checklist | Be open source under an OSI licence: Apache-2.0 by default, or MIT, BSD-2 or BSD-3. Eligibility gate: "Reproducible setup from documented commands". |
| [docs/CHALLENGE_SPEC.md](CHALLENGE_SPEC.md), Eligibility Gates | "The tool runs from the documented commands in the README, from a clean checkout, with no undocumented manual steps." No committed secrets. Dependencies must have permissive licences. |
| [docs/CHALLENGE_HANDBOOK.md](CHALLENGE_HANDBOOK.md), "Data rules" | "The code license does not cover data. Each dataset keeps its own terms, and we must check them." Also: "The tool must fetch data automatically from the authoritative source, with minimal manual steps." |
| [SUBMISSION_CHECKLIST.md](../SUBMISSION_CHECKLIST.md) | Same gates: reproducible setup, automated tests, no secrets, an OSI licence. |
| [docs/DATA_COMPLIANCE.md](DATA_COMPLIANCE.md), owner decisions of 2026-10-25 | D1: accept public records with no licence. D2: accept Internet Archive copies, with date and checksum. D3: keep fragile report screens. D6: hand-coded rules are a documented manual step. |

**Reading of the rules.**
- **Setup is a pass/fail gate.** It must run from the README on a clean checkout.
- **Data acquisition must be automated,** but "minimal manual intervention" is allowed.
  - So a documented one-time manual step is defensible: a hand download stored with its checksum, or hand-coded law text.
  - An undocumented step, or one that lives only on one machine, is not.
- **Our code licence (Apache-2.0) meets the rules.** The licence check in `scripts/test.sh` covers dependencies.

## 2. What the live numbers depend on

**Column key:**
- **script?** Fetched by a committed script: Yes, No, or Partly.
- **committed?** Is the raw file in git, and is the derived `reference/` file in git? Raw data is never committed (`.gitignore`, `data/*`). Every `reference/` file named below is committed.
- **risk:** Low, Med or High, for a rebuild on a new computer.

### Shared all-housing baseline (v4, used by middle housing and TOD)

| input | used for | how obtained | script? | key/login? | licence | redistributable? | committed? | risk |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Census Building Permits Survey (BPS) place, county and state files | permit history, 2027–2031 projection | `scripts/build_foundation.py`; `build_housing_baseline.py --fetch` (state files 1990–2014) | Yes | No | Public domain | Yes | raw no; `reference/housing_baseline_*.csv` yes | Low |
| ACS 2020–2024, TIGER 2024, PEP V2025 | area list, homes | `scripts/build_foundation.py` | Yes | No | Public domain | Yes | raw no; reference yes | Low |
| Bake-off inputs: 1990 P.L. 94-171 file and decennial housing units through the Census API | the v4 90% range (`reference/baseline_range_r4_wisconsin.csv`, read by `build_housing_baseline.py`) | `scripts/fetch_baseline_bakeoff.py` | Yes | **Census API key (free)** | Public domain | Yes | raw no; reference yes | Med: the README says "the main pipeline needs no key", which is wrong here |
| Range rounds 1–4 | the multipliers behind 56,500–218,865 (homes over 2027–2031) | `run_baseline_bakeoff.py`, then `run_baseline_range.py`, `_similar.py` and `_r4.py` | Yes | No | Team-made | Yes | reference yes | Med: the run order is not in the README |
| Milwaukee MPROP | Milwaukee under-count check | `scripts/build_wi_more_cities.py` and others | Yes | No | CC BY | Yes, with credit | raw no; reference yes | Low |

### Middle housing (−482 to 4,515 extra homes in 2–4 unit buildings, 2027–2031, 90% range)

| input | used for | how obtained | script? | key/login? | licence | redistributable? | committed? | risk |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Census BPS place files, all U.S. regions, 2012–2025 (`data/raw/census_bps_place_us`) | Test 1: the four-state rate difference behind the range | `fetch_bps()` in **`scripts/run_parking_comparison.py --fetch`**, a parking script | Yes, but in another reform's script | No | Public domain | Yes | raw no; `reference/middle_test1_summary.csv` yes | Med: the middle chain depends on a parking script nobody would think to run |
| Census county adjacency 2023 | dropping comparison counties that border OR or CA | URL and checksum logged in `data/raw/census_county_adjacency/_downloads.json`; **no script in the repo downloads it** | No | No | Public domain | Yes | raw no; reference yes | Med: easy to add a fetch |
| ACS 2020–2024 B25024, national table-based file | single-family homes per place | `scripts/build_foundation.py` download (`census_acs5_2024_tbsf`) | Yes | No | Public domain | Yes | raw no | Low |
| HCD APR Table A2 | California check inside Test 1 | data.ca.gov, by script | Yes | No | "License not specified" (DATA_COMPLIANCE F5) | Public record (D1) | raw no | Low to Med |
| Comparison-screen state lists; first-year timing and 5–6 unit share constants | which states count as comparisons; the 2027 ramp; side lines | **Hand-coded** in `scripts/middle_power_check.py`, `middle_test1_states.py` and `run_middle_wisconsin.py` (`FIRST_YEAR`, `SHARE_56`) | No (by design) | No | Team-made, from law text and earlier runs | Yes | in code | Low: documented, but the source of each typed constant should be cited |
| Wisconsin single-family homes by area | applying the rate to Wisconsin | `reference/pooled_wi_y_by_area.csv` (ADU pipeline) | Yes | No | Team-made from ACS | Yes | yes | Low |
| `reference/middle_in_out.csv` | "In and out of the model" text | Hand-written | n/a | No | Team-made | Yes | yes | Low |

**Rebuild test.**
- `scripts/run_middle_wisconsin.py` and `scripts/build_middle_bundle.py` re-ran in the clean clone with no raw data. They gave identical files (run id `middle-11f3a9b9cf`).
- `middle_test1_states.py` fails without the raw BPS files, as expected.
- No README row or rebuild document gives the middle chain.

### TOD, option D (3,922 to 16,335 extra homes near stops, 2027–2031, 90% range)

The tool's three lines come from:
- **Central:** the average effect at the 11 training places (D-11).
- **Lower:** the edge-test floor.
- **Upper:** the central scaled to a 15% district.

Each line is multiplied by Wisconsin's lot acres within ¼ mile of rail and rapid stops (`build_tod_optiond_line.py`, `build_tod_causal_lines.py`).

| input | used for | how obtained | script? | key/login? | licence | redistributable? | committed? | risk |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| National Transit Map stops and routes; 15 Wisconsin agency GTFS feeds | Wisconsin stops (`reference/tod_stops.csv`) | `scripts/fetch_tod_transit.py` | Yes | No | NTM public domain or CC BY 3.0; agencies mostly none stated (D1); MCTS developer terms, through a Mobility Database copy | Stop facts, yes | raw no; reference yes | Low. Madison Metro GTFS is correctly **not** used (AQ-045) |
| Milwaukee MPROP, Madison tax parcels, V12 statewide parcels, 2020 Census blocks | Wisconsin lot acres within ¼ mile (`tod_station_areas.csv`, `tod_station_area_wisconsin_versions.csv`) | `fetch_tod_parcels_zoning.py`, `build_tod_station_areas.py`, `build_tod_station_wisconsin.py` | Yes | No | CC BY; Madison none stated (D1); V12 free with citation; Census public domain | Aggregates, yes | raw no; reference yes | Med: see the `tod_lot_model` row |
| `data/processed/tod_lot_model/wi_lots.parquet` | read by `build_tod_station_wisconsin.py` for the reform-area flag | Reported as restored from Ryan's "My Book" backup. Nothing in the repo records the restore; the file permissions (`rwx------`, POSIX ACL) fit a copy back from an external drive. A script exists to rebuild it: `run_tod_lot_model_wisconsin.py --stage build` | Yes (untested) | No | Team-made from the rows above | n/a (local) | no | Med: the rebuild has not been tested on a clean machine |
| Training places' parcels, permits and reform maps: NYC, Philadelphia, Austin, Charlotte, Chicago, Denver, Portland, Seattle (2), Salt Lake City, Saint Paul (`data/raw/tod_radius_programs`, `tod_cases`, `tod_new_cities`) | the measured effects (`reference/tod_station_area_effects_by_city.csv`) | `fetch_tod_radius_programs.py`, `fetch_tod_cases*.py`, `fetch_tod_new_cities.py`, `scripts/station_cases/*.py`; per-file URL and checksum in each `manifest.json` | Yes, mostly | No | Seattle public domain; Denver CC BY 3.0; NYC and Chicago terms of use; Philadelphia, Charlotte and Saint Paul as-is or none (D1); Austin "verify" | Aggregates, yes. Raw files hold owner and contractor names, so keep them local | raw no (about 10 GB); reference yes | Med. On disk but in no manifest: Cook County 2026 parcel files (4 files) and 9 Austin station-plan PDFs. The Chicago ordinance PDF folder has no manifest |
| **Hand check of every lot with 100+ new homes** (`data/processed/tod_station_area/hand_check_big_lots.csv`) | corrects permit counts before the effects are measured: 119 "wrong count" and 14 "duplicate" hand rows, out of 1,442 hand-entered rows across 58 cases, plus 3,929 rule rows | Typed by hand (case, lot, evidence, source URL). Rule rows come from `build_tod_hand_check_rules.py` | **No** (hand-entered) | No | Team-made, from public permits | Holds permit numbers: share it as a corrections table only | **No: only on Ryan's Mac, not in git** | **High.** `build_tod_station_lot_table.py` (`apply_hand_check`) and `run_tod_station_model.py` **skip it silently if it is missing**. A fresh rebuild would then give a different central line with no warning |
| Stop table for the training places' stops (`reference/tod_stop_table.csv`) | stop points used by `fix_tod_station_acres.py` (land counted once) | `build_tod_stop_table.py`, from Mobility Database `latest.zip` GTFS copies, NTD and Wikidata (CC0) | Yes | No | RTD: "must agree before download"; **Metra licence page gave HTTP 403 to scripts, terms not re-read**; CTA and MTA developer terms; UTA host down; TheBus none found | Stop coordinates are facts; check RTD and Metra terms | raw no; reference yes | Med: `latest.zip` changes over time, so a rebuild can drift, though the checksums show it |
| LODES, EPA Smart Location Database, NRHP | traits for the lot model ("little" side line and checks) | `fetch_tod_station_traits.py` | Yes | No | Public domain | Yes | raw no; reference yes | Low |
| Lot model fits (`reference/tod_optiond_wisconsin_lot_place_fix_equal_fill_k5_s1.csv`) | the "little" side line | `run_tod_optiond.py`: the hidden-place loop takes **about 11 hours** for D-11 at ¼ mile (OPTION_D_PLAN.md) | Yes | No | Team-made | Yes | yes | Med: long run |
| Milwaukee and Madison zoning rules (`reference/tod_zoning_rules_*.csv`) | current-law capacity | **Hand-coded** from code text (D6); Milwaukee chapters through Internet Archive (D2), because the city site blocks scripts | No (by design) | No | Public law | Yes | yes | Low: documented |
| CBRE cap-rate and IREM expense PDFs | method B diagnostics only; no adopted number | Downloaded by hand with curl; figures typed into `run_tod_model.py` | No | No | © CBRE, © IREM; figures cited, files not redistributed | No (cite only) | raw no | Low: optional, and the script skips them |
| Vancouver council PDF, MBTA compliance sheet (`tod_bc_toa`, `tod_mbta`) | research only, not in the bundle | Blocked to scripts (HTTP 403). Read through a web reader; the Vancouver PDF is marked `not_saved` | No | No | Vancouver OGL; mass.gov terms not verified | n/a | raw no | Low now. Fix before either feeds the tool |
| OpenStreetMap | not used by TOD or middle housing (parking only) | n/a | n/a | n/a | ODbL | n/a | no | None |

**Rebuild test.**
- `build_tod_optiond_line.py`, `build_tod_causal_lines.py` and `build_tod_bundle.py` re-ran in the clean clone with no raw data. They gave identical files (run id `tod-45b353aafc`, 51 of 51 bundle checks passed).
- `run_tod_model.py --cached` fails without raw data (`data/raw/tod_capacity/v12_milwaukee.geojson`), as expected.
- **The README's TOD rebuild order is out of date.** It lists the Gate 3 chain (`run_tod_model.py` and so on) but none of the steps behind today's lines:
  - the fetch scripts for the training places;
  - `build_tod_station_lot_table.py` per case, then `fix_tod_station_acres.py`, `enrich_tod_station_lots.py` and the hand-check file;
  - `run_tod_station_model.py`, then `build_tod_station_wisconsin.py`;
  - `run_tod_optiond.py`, `run_tod_causal_edge_expand.py`, `build_tod_optiond_line.py` and `build_tod_causal_lines.py`;
  - `export_tod_line_draws.py`.
- The raw TOD inputs total roughly 15 GB or more on disk. The station-area tables alone are 3.4 GB.

### ADU (8,055 to 13,666 extra ADU permits, 2027–2031, 90% range): summary of [docs/adu/DATA_RULES_CHECK.md](adu/DATA_RULES_CHECK.md)

| input | used for | how obtained | script? | key/login? | licence | redistributable? | committed? | risk |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| California HCD APR Table A2; Washington OFM workbook | state adoption paths | Script (CA); stable URL (WA) | Yes (CA); WA fetchable | No | CA public domain unless marked; WA public domain | Yes | raw no; reference yes | Low. **Only CA and WA fully meet the rules** |
| Utah, Oregon, Maine and Rhode Island reports | state adoption paths | PDFs. The Utah parser was in a scratchpad. Maine only from mirror hosts. **RI is blocked by a web challenge** | Partly | No | No open licence (UT, OR, ME); RI may be copied with credit | Partial | counts typed into code | Med: **partial** |
| Massachusetts EOHLC ADU tracker | state adoption path | **Downloaded by hand by Ryan.** mass.gov and its Tableau view block scripts (403 and a bot challenge) | No | No | Mass.gov terms allow research use | Counts, with credit | typed into code | High: **no source we can script** |
| Vermont (CCRPC inventory) | state adoption path | ArcGIS query | Yes, but not in a build script | No | No licence | Unclear | typed into code | High: **no compliant source** |
| All 7 non-CA state counts | the range's test states | **Typed into `SERIES` in `missing_middleware/comparison/statewide_states.py`.** The build does not re-read the source files | No | No | as above | n/a | in code | High |
| Wisconsin local ADU rules (37 places) | which rules each place has | **Hand-coded** from official code text, with a URL on every row (D6) | No (by design) | No | Public law | Yes | yes | Low: documented |
| ADU bundle inputs in `data/processed/` (`model_run`, `foundation`, `districts`, `adu_predictive/run3`) | the ADU bundle | Built by the Gate 2–5 scripts. The "where" view's panel (`build_adu_predictive_panel.py`) needs a **free Census API key** | Yes | Key for `adu_predictive` | Team-made | Yes | **no** | Med: the ADU bundle can't be rebuilt from committed files alone |

Dropping the failing states barely moves typical adoption (9,757 to 11,063 extra ADU permits), but it widens the range quickly (DATA_RULES_CHECK.md §3). The proposed fix is a one-time stored download with a checksum.

## 3. The reproduce path

- **Setup and run.** These follow the README and need no data and no secret.
  - `scripts/setup.sh` installs uv and npm packages.
  - `scripts/run_tool.sh` uses the committed bundles when `data/processed/model_run` is absent.
- **Tests.**
  - `scripts/test.sh` runs offline unit tests and the licence check.
  - `scripts/test_ui.sh` runs bundle tests, the npm licence check, the build and Playwright.
  - `tests.test_ui_bundle` passed in the clean clone (25 tests). `test_bundle_is_current` is skipped there by design.
- **CI.** The `ci.yml` job runs both test scripts on Ubuntu from a fresh checkout, which is the evidence for the gate. CI status was not checked today, because that would need a network call.
- **Committed `reference/` files.** There are 1,317 of them (166 MB). They make the TOD and middle bundles and the TOD lines rebuildable without raw data (tested). They do not cover the ADU bundle.
- **Census API key.** The README says only `fetch_samples.py` uses the key. In fact these also need it:
  - `fetch_baseline_bakeoff.py` (baseline range);
  - `build_adu_predictive_panel.py` (ADU "where" view);
  - `fetch_middle_tracts.py` and `fetch_adu_place_variables.py`.

  The key is free, which meets the rules, but the README is wrong.
- **System tools.**
  - `pdftotext` is needed by more adapters than the README says.
  - The Kaukauna OCR uses macOS `sips` (DATA_COMPLIANCE F6, still open).
- **Long runs.**
  - The TOD hidden-place loop takes about 11 hours.
  - The ADU pooled revision takes about 3.5 minutes.
  - The Madison permit fetch takes about 40 minutes the first time.
  - On Ryan's Mac, raw data is 30 GB and processed data is 11 GB.

## 4. Fix list, most important first

1. **Commit the TOD hand-check corrections** in a privacy-safe form, and fail loudly without them.
   - Write a `reference/` table: case, window, a stable lot key or permit number, class, corrected homes, source URL. Leave out addresses and full parcel ids.
   - Make `apply_hand_check` and `run_tod_station_model.py` stop with an error when the file is missing, instead of skipping it.
   - This is the one input behind a live headline that exists only on Ryan's Mac.
2. **ADU state counts** (from DATA_RULES_CHECK.md, option 1).
   - Store the one-time hand downloads (MA, RI, ME) with date and checksum, and make the build read them instead of the typed `SERIES`.
   - Commit the Utah parser.
   - Decide whether to keep Vermont and Massachusetts. That is Ryan's call.
3. **Write one rebuild script or page per reform,** from raw data to bundle:
   - TOD option D (the steps listed in section 2);
   - middle housing (`run_parking_comparison.py --fetch`, county adjacency, `middle_test1_states.py`, `run_middle_wisconsin.py`, `build_middle_bundle.py`);
   - the baseline range (bake-off, rounds 1–4, `build_housing_baseline.py`).

   Then update the README's command table, whose TOD row describes the retired Gate 3 chain.
4. **Close the small fetch gaps.**
   - Add a download for `census_county_adjacency`.
   - Move the BPS place fetch out of the parking script.
   - Record the Cook County 2026 files, the Austin plan PDFs and the Chicago ordinance PDF in manifests.
5. **Fix the README's key note.** Say a free Census API key is needed for the baseline range, the ADU "where" view and the middle tract data.
6. **Update DATA_PROVENANCE.md and DISCLOSURES.md.** Both were last updated 2026-11-11. They don't list:
   - the TOD training-place sources (`tod_radius_programs`, `tod_cases`, `tod_new_cities`);
   - LODES, SLD and NRHP;
   - the stop-table GTFS terms;
   - the middle Test 1 inputs;
   - the baseline bake-off inputs.
7. **Check two transit licences.**
   - Re-read Metra's GTFS terms in a browser; scripts got HTTP 403.
   - Confirm RTD's "agree before download" terms allow our use.
   - Or rely only on the committed stop coordinates, and record that decision.
8. **Test the `tod_lot_model` rebuild once on a clean machine** (`run_tod_lot_model_wisconsin.py --stage build`). Note in the TOD docs that the local copy was restored from a backup.
9. **Pin moving sources.** Mobility Database `latest.zip` feeds and live city portals change, so a rebuild can drift. Say so in the docs, and compare against the logged checksums.
10. **Make the ADU bundle rebuildable from committed files,** or say plainly in the README that it needs the Gate 2–5 builds (about 1.7 GB).
