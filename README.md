# Missing Middleware

An interactive tool for Wisconsin legislators and legislative aides that estimates how statewide housing reforms could change housing permitted over 2027–2031, compared with current law: an accessory dwelling unit (ADU) law, middle housing and transit-oriented density (TOD). Parking requirement reduction was studied but is not modelled ([why](docs/parking/PARKING_STUDIED_NOT_MODELLED.md); AQ-081). Pick a reform in the header. Each reform has its own outcome and evidence ([Model & Assumptions Overview](docs/MODEL_AND_ASSUMPTIONS.md); [Policy Scenario Comparison](docs/POLICY_SCENARIO_COMPARISON.md)); the ADU section below describes the ADU reform. Headlines, 2027–2031, as 90% ranges (uniform display, owner 2026-11-05; [UNIFORM_DISPLAY_SPEC.md](docs/UNIFORM_DISPLAY_SPEC.md)). Each reform shows its 90% range only; labelled side lines give context and are never the result:
- **ADU:** 7,885 to 14,679 extra ADU permits (second homes on single-family lots), 90% range, on a 793-permit current-law baseline. It covers law-side error only (how far the model missed 6 statewide-law states it had not seen). Side lines: typical adoption (the former central) 10,758; median path of the 7 statewide-law states 8,760; Like OR & RI (lowest statewide adoption) 6,330; Like CA (highest statewide adoption) 21,517. Vermont is out of the ADU model since 2026-12-10 (owner rule; [VERMONT_OUT_RESULTS.md](docs/adu/VERMONT_OUT_RESULTS.md)). De Pere and Pleasant Prairie are out of the Wisconsin rate pools since 2026-12-11 (owner; contest-rules terms check). Every model input is fetched by script since 2026-12-11 (owner rule; [SCRIPTED_FETCH_RESULTS.md](docs/adu/SCRIPTED_FETCH_RESULTS.md)).
- **Middle housing:** −482 to 4,515 extra homes in 2–4 unit buildings, 90% range, on the 118,148-home all-housing baseline (v6). The law allows 2–6 homes on every parcel now limited to one house, up to 3 stories. The evidence can't tell yet whether it raises building: most of the range is above zero, but it includes a small fall. Side lines: four-state measured result 1,570; all 1–4 unit buildings 3,867; adding 5–6 unit buildings 4,188; all building sizes 7,516 ([WISCONSIN_PLAN_LOCKED.md](docs/middle/WISCONSIN_PLAN_LOCKED.md)).
- **TOD:** 4,184 to 16,288 extra homes near stops, 90% range (fake reform stops), on a 15,343-home near-stop baseline. The modelled law is option D (AQ-071): by-right apartment districts on over 15% of the lot acres within ¼ mile of qualifying rail, streetcar and commuter rail stations. The district allows up to 85 ft (7 stories) and has no parking minimums. A qualifying station is a passenger stop on a rail, light rail, streetcar or commuter rail line listed in the federal National Transit Map. Closed, abandoned and freight-only stations are not listed there, and Amtrak intercity stations do not count. Stops within 150 m of each other count as one station, with the ¼ mile measured from its centre. Bus stops do not count, including bus rapid transit such as Madison's Rapid Route A and Milwaukee's CONNECT 1. In Wisconsin today they are the stations of The Hop and the Kenosha streetcar, and Metra's Kenosha station (commuter rail counted at the rail rate). The main estimate uses the studied districts as they were: on average 12% of the lots and 18% of the lot acres within ¼ mile. Side lines include the average district place (the former central) 10,028, the edge test 3,958 and the 15% district 12,521.
- **Parking reduction: off the tool since 2026-11-12 (AQ-081); studied, not modelled ([why](docs/parking/PARKING_STUDIED_NOT_MODELLED.md)).** Former line, kept for the record: −46,268 to +19,649 extra permitted homes, 90% range, on the 125,081-home all-housing baseline (v5; −39.2% to +16.6% of v6's 118,148). The range spans both a loss and a gain. Side lines: measured average of 74 repeal places −15,380; median repeal place −1,557; Oregon's state mandate about +16,848.

The results are not added together: they overlap (TOD homes are part of the all-housing count, and the ADU law already removes parking requirements for ADUs).

## What the tool does: the ADU reform

The tool runs locally in a web browser and shows the adopted Gate 3 model ([Gate 3 packet](docs/gate3/README.md)); the browser runs no model, it reads a precomputed bundle.

**Outcome.** Second-home permits at issuance on lots that already have a single-family home: ADUs plus single-family-to-duplex conversions. They are not completed homes, and every result is for an area, never for a lot. A rate is permits in a year ÷ thousands of one-unit detached homes (Wisconsin has 1,839,569, ACS 2020–2024).

**Headline (model output, 2027–2031, law in effect 1 January 2027, stylized).** All numbers are second-home permits summed over the five years 2027–2031, statewide; the source of truth is [`reference/adu_model_statewide.csv`](reference/adu_model_statewide.csv) (adopted run, AQ-043, the 2026-10-28 ask-why fixes, AQ-061, the 2026-10-29 audit fixes, AQ-064, the 2026-10-31 law-year rule and no-reform trend, AQ-065, Madison on the statewide model from 2026-11-01, AQ-066, and Massachusetts' 2025 count divided by a full year, AQ-067, in [ASSUMPTIONS_AND_QUESTIONS.md](docs/ASSUMPTIONS_AND_QUESTIONS.md); Vermont out, owner 2026-12-10, [VERMONT_OUT_RESULTS.md](docs/adu/VERMONT_OUT_RESULTS.md); De Pere and Pleasant Prairie out of the Wisconsin rate pools, owner 2026-12-11).
- Under current law: **793** permits. Today's rates would give 535; the baseline also rises 7.3% a year, as ADU permits did in places with no statewide law (AQ-065).
- Added by the law: **7,885 to 14,679** additional permits (90% range). Side lines: Like OR & RI (lowest statewide adoption) **6,330**; typical adoption **10,758**; Like CA (highest statewide adoption) **21,517**. The side lines show how much the statewide-law states differ; they are not the result. How each input moves these numbers is in [`reference/adu_model_sensitivities.csv`](reference/adu_model_sensitivities.csv).

**Seven screens.**
1. **Wisconsin today:** housing units, single-family homes, vacancy (including seasonal homes), homes permitted and the production rate (9.0 per 1,000 housing units in 2025), housing mix, and, labelled separately, the ADU baseline and addition.
2. **Statewide comparison:** the modelled law, the three scenarios explained, annual and five-year permits, and the adoption reference line (8,760 permits over 2027–2031: the median observed path of the seven statewide-law states; [`reference/adu_model_reference_lines.csv`](reference/adu_model_reference_lines.csv)).
3. **Where:** county, municipality, Assembly-district and Senate-district map (area fills only) with a year slider, a details panel, and a searchable table that reconciles to the state.
4. **How sure:** how much of the addition rests on observed, calculated and assumed current-law rates, a switch for how places with uncoded local rules behave (three precomputed runs), the sensitivity analysis, robustness checks, and the strongest challenges.
5. **Why:** evidence and assumption cards with links to the write-ups, and the comparison-state charts.
6. **Pilot examples:** Madison and Sun Prairie: current rules with ordinance sections, observed permits, and the forecast. Pleasant Prairie was dropped on 2026-12-11 (its portal's robots.txt bars the report path).
7. **Brief:** a printable three-page summary.

Owner decisions carried into Gate 5: since 2026-11-01 (AQ-066) Madison follows the statewide model like every other place. Its central addition is 383 permits over 2027–2031 (209 lower, 805 upper; Vermont out, 2026-12-10); it was 111 on its former path. The former path of similar cities in Washington and Oregon is now a sensitivity. Madison's rules are not at the benchmark (parking, excluded neighbourhoods). California's 91 already-permissive cities also rose several-fold after the state law (0.40 permits per 1,000 single-family homes per year in 2016; 5.33 in 2022). Since 2026-10-28 (AQ-061) the few small villages whose home values lie beyond California's range are capped at California's largest value gap (flagged in [`reference/adu_model_value_capped_places.csv`](reference/adu_model_value_capped_places.csv)); the Gate 4 choice was no cap. The Gate 5 decision packet is [docs/gate5/README.md](docs/gate5/README.md).

## Command contract

The Gate 4 interactive ADU tool runs locally with the first two commands below (Python 3.12+ and Node.js 20+). The committed JSON bundle in `ui/public/runs/` lets the tool run without the data builds; the build commands reproduce every input from public sources.

| Step  | Command | Notes |
| ----- | ------- | ----- |
| Setup | `bash scripts/setup.sh` | Installs Python dependencies into `.venv` with [uv](https://docs.astral.sh/uv/) (installs uv if missing) and the tool's npm packages in `ui/` |
| **Run the tool** | `bash scripts/run_tool.sh` | Rebuilds the JSON bundle from the adopted model outputs (when `data/processed/model_run/` exists), builds `ui/`, and serves it at http://127.0.0.1:4173/. If port 4173 is taken, set another: `PORT=4199 bash scripts/run_tool.sh` |
| TOD reform | (same command) | The TOD reform is at http://127.0.0.1:4173/#/tod/ (pick it in the header). Its bundle rebuilds from committed files with `uv run python scripts/build_tod_bundle.py`. The full rebuild from raw sources (training places, hand check, station model, option D, edge test, lines) is in [docs/REBUILD.md](docs/REBUILD.md#tod-option-d-the-tools-lines) |
| Middle housing | (same command) | Its bundle rebuilds from committed files with `uv run python scripts/run_middle_wisconsin.py` then `uv run python scripts/build_middle_bundle.py`. Raw inputs: `uv run python scripts/fetch_middle_inputs.py`; full order in [docs/REBUILD.md](docs/REBUILD.md#middle-housing) |
| Shared baseline | — | Rebuild order (bake-off, range rounds, `build_housing_baseline.py`) in [docs/REBUILD.md](docs/REBUILD.md#shared-all-housing-baseline-v4) |
| Parking (not in the tool) | — | Studied, not modelled; taken off the tool on 2026-11-12 (AQ-081). The research rebuild order is in [docs/parking/REBUILD.md](docs/parking/REBUILD.md); the tool with parking is preserved at git tag `parking-ui-before-removal-2026-11-12`. |
| Test  | `bash scripts/test.sh` | Offline unit tests of parsing, classification, matching, and contracts, then the Python dependency licence check (`scripts/check_python_licenses.py`; fails on any licence outside the permissive allowlist; no exceptions since the geometry was rewritten without GEOS/PROJ on 2026-11-02, see [DISCLOSURES](docs/DISCLOSURES.md#dependency-licenses)) |
| Test the tool | `bash scripts/test_ui.sh` | Bundle tests (reconciliation, lower ≤ central ≤ upper, bundle = reference CSVs, missing ≠ 0), npm licence check, type check, build, and Playwright smoke tests (desktop and mobile Chromium). In a fresh clone one bundle test, `test_bundle_is_current`, is skipped: the bundle's run id is a hash of its 50 input files, and only a full rebuild with the data builds on disk (about 1.7 GB) can confirm that the committed bundle is current |
| Build the tool's data bundle | `uv run --all-extras python scripts/build_ui_bundle.py` | Writes `ui/public/runs/<run_id>/` (about 4.0 MB, 14 files) from `reference/adu_model_*.csv`, the unknown-rules and district tables, the baseline, coverage and rule tables and `data/processed/`; copies the simplified district outlines into the bundle; the run id is a hash of the inputs. Run it last in the Gate 5 rebuild order below |
| Gate 5 rebuild order (model side) | `uv run python scripts/fetch_legislative_districts.py` (once) → `uv run python scripts/build_wi_baseline.py` → `uv run python scripts/run_pooled_revision.py` (about 3.5 minutes) → `uv run python scripts/run_adu_placebo.py` → `uv run python scripts/run_adu_model.py` → `uv run python scripts/run_baseline_only_effects.py` → `uv run python scripts/run_unknown_rules_variants.py` → `uv run python scripts/build_district_allocation.py` → `uv run python scripts/run_gate5_checks.py` | The fetch downloads the 2024 Assembly and Senate districts (LTSB) and the 2020 Census blocks (291 MB) into `data/raw/`. Then: the adopted run; the three unknown-rules runs; the district allocation; the Gate 5 self-check tables. Then rebuild the bundle (row above). See [docs/gate5/MODEL_CHECKS.md](docs/gate5/MODEL_CHECKS.md) |
| Develop the tool | `cd ui && npm run dev` | Live-reloading dev server at http://127.0.0.1:5173/ |
| Fetch map outlines | `bash scripts/fetch_map_outlines.sh` | Downloads the 2024 Census cartographic boundary files (about 13 MB, shoreline-clipped) that the map draws; needed only to rebuild the bundle |
| Build statewide foundation | `uv run python scripts/build_foundation.py` | Downloads about 270 MB of public Census files (no API key) into `data/raw/` and builds `data/processed/foundation/` |
| Build Madison permits | `uv run python scripts/build_madison_permits.py --fetch` | About 40 minutes the first time; omit `--fetch` to rebuild from cache |
| Build comparison-city permits | `uv run python scripts/build_comparison_permits.py --fetch` | Sun Prairie (Pleasant Prairie dropped 2026-12-11: its portal's robots.txt bars the report path) |
| Rebuild local ADU rule tables | `uv run python scripts/build_reference_rules.py reference reference data/processed/adu_mention_scan` | Needs `uv run python scripts/scan_adu_mentions.py` first (network) |
| Build California BPS (comparison state) | `uv run python scripts/build_ca_bps.py` | Census BPS for California 2010–2025, for the California comparison study |
| Gate 2 review map | `uv run python scripts/build_gate2_review_map.py` | Writes `data/processed/review/gate2_map.html`; needs the builds above |
| Refresh the SBOM | `bash scripts/export_sbom.sh` | Exports GitHub's dependency-graph SBOM (SPDX 2.3 JSON, same as Insights → Dependency graph → Export SBOM) to [`sbom/sbom.spdx.json`](sbom/sbom.spdx.json); needs the GitHub CLI signed in |

Environment: macOS or Linux with Python 3.12+, Node.js 20+ for the tool, and internet access for the build steps. The Playwright tests use an installed Chromium (`cd ui && npx playwright install chromium` if none is present). No secrets are required; a free Census API key is needed only for the raw-data steps named below. `pdftotext` (poppler) is only needed for the optional Howard fallback adapter.

Environment variables go in a local `.env` file, which git ignores (so do `.env.example` and every other `.env.*` file). The only one is `CENSUS_API_KEY`, free from https://api.census.gov/data/key_signup.html. Running the tool and rebuilding its bundles from committed files need no key. Some raw-data rebuild steps do: `scripts/fetch_baseline_bakeoff.py` (baseline range), `scripts/build_adu_predictive_panel.py` (ADU "where" view), `scripts/fetch_middle_tracts.py`, `scripts/fetch_adu_place_variables.py` and `scripts/fetch_samples.py`. Scripts don't load `.env` themselves: run `set -a; source .env; set +a` first.

## Data

The ADU tool uses Census housing estimates (ACS 2020–2024, Population Estimates Vintage 2025, Building Permits Survey 2015–2025), TIGER/Line 2024 areas and cartographic boundary files for the map, coded local ADU ordinances, city permit records for Madison and Sun Prairie, and permit series from seven states with statewide ADU laws (Vermont's series is kept on file but is out of the model since 2026-12-10). The map's lake-clipped outlines come from `data/raw/census_cb_2024/` (Census cartographic boundary files 2024, 1:500,000), fetched by `bash scripts/fetch_map_outlines.sh`. See the [data-source plan](data/DATA_SOURCES.md#project-data-plan-for-wisconsin) and [Project Plan](docs/PROJECT_PLAN.md).

Automated acquisition and preparation commands for the statewide foundation and pilot permits are listed in the command contract above. Do not commit raw or large datasets; follow [data/README.md](data/README.md). Record the exact releases and transformations used in [Data Provenance](docs/DATA_PROVENANCE.md).

## Documentation

- [Project Plan](docs/PROJECT_PLAN.md) — scope, two-part workflow, data strategy, and next milestones
- [MVP Execution Plan](docs/MVP_EXECUTION_PLAN.md) — sequential scenario MVPs, multi-agent work packages, self-checks, and step-by-step owner review gates
- [Challenge Handbook and Rules digest](docs/CHALLENGE_HANDBOOK.md) — key dates, deliverables, gates, and scoring in one place
- [Challenge Specification](docs/CHALLENGE_SPEC.md) — what to build and how it is scored
- [Model & Assumptions Overview](docs/MODEL_AND_ASSUMPTIONS.md) — how the tool works and what it assumes
- [Policy Scenario Comparison](docs/POLICY_SCENARIO_COMPARISON.md) — scenario ranking and drivers
- [Data Provenance](docs/DATA_PROVENANCE.md) — sources, licenses, and cleaning steps
- [Disclosures](docs/DISCLOSURES.md) — AI tools, pretrained models, and external services
- [Presentation Guide](docs/PRESENTATION_GUIDE.md) — slide deck and demo video guidance

## License

This project is licensed under the **Apache License 2.0** (see [LICENSE](LICENSE)), the challenge's recommended default because its express patent grant is the safest choice for tools that may later be adopted or integrated downstream.

The challenge also permits **MIT**, **BSD 3-Clause**, and **BSD 2-Clause**. If you choose one of these instead, replace the LICENSE file with the full text of your chosen license and update this section. Copyleft licenses (GPL, AGPL, LGPL, MPL, EUPL) and public-domain dedications (CC0, the Unlicense) are **not** permitted for submission code. Your dependencies must also be permissively licensed — see docs/DISCLOSURES.md.

## Team

**Missing Middleware**

- TODO (owner): list each team member's name and role here. All contributors must agree to the license and the challenge's [Official Rules](https://housingchallenge.turnout.rocks/rules.html).
