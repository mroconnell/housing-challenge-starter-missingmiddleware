# Missing Middleware

An interactive tool for Wisconsin legislators and legislative aides. It estimates how three statewide housing reforms would change the number of homes permitted in Wisconsin over the first five years after each law takes effect (Years 1 to 5), compared with current law. The reforms are an accessory dwelling unit (ADU) law, middle housing, and transit-oriented development (TOD).

**Open the tool:** https://mroconnell.github.io/housing-challenge-starter-missingmiddleware/ (no account, key or install needed). It also runs on your own computer with `bash scripts/run_tool.sh` (see Quick start below).

**Submitted documents:**
- [Model and Assumptions Overview (PDF)](docs/paper/MODEL_AND_ASSUMPTIONS_OVERVIEW.pdf): how each estimate is built and tested, and every assumption. A text version is in [docs/paper/MODEL_AND_ASSUMPTIONS_OVERVIEW.md](docs/paper/MODEL_AND_ASSUMPTIONS_OVERVIEW.md).
- [Assumptions Detail](docs/paper/ASSUMPTIONS_DETAIL.md): the full text of every assumption row.
- [Policy Scenario Comparison](docs/POLICY_SCENARIO_COMPARISON.md): the reforms side by side.
- [Slide deck (PDF)](docs/deck/MISSING_MIDDLEWARE_SLIDES.pdf): the 30-slide presentation.
- [Demo video](https://youtu.be/p3DwE1oS6CA): a walk-through of the tool.

The other files in `docs/` are our dated development record: plans, test write-ups and method notes made while we built the model. Some describe methods or numbers we later replaced. Where they differ, the submitted documents above are current. [docs/README.md](docs/README.md) is a guide.

## Results

Each law takes effect on 1 January of Year 1. In this run, Year 1 is 2027. Every number below is a total over Years 1 to 5, statewide. Each range is set wide enough to catch the real answer 9 times out of 10, based on how results varied across real places.

| Scenario | What is counted | Projected range, Years 1 to 5 | How the range was set |
| --- | --- | --- | --- |
| Current law (baseline) | All homes in building permits, as the Census Building Permits Survey counts them | 53,834 to 208,537 homes (central 118,148) | Tested by forecasting 50 states and DC from past years: 88.3% of 600 tests (forecasts made 2009–2020) fell inside |
| ADU law | ADU permits | 8,674 to 21,328 ADU permits | Hold-out test: the model predicted 6 states it had not seen, and 5 of 6 fell inside |
| Middle housing | Extra homes in 2 to 4 unit buildings | −482 to +4,515 extra homes | Placebo law states: the same method run on states that passed no law |
| TOD | Extra homes near qualifying rail, streetcar and commuter rail stations | 493 to 2,157 extra homes | Placebo reform stations: the same method run on stations that got no rezoning |

The results are not added together, because they overlap. Parking requirement reduction was studied but is not modelled, because every test of it was too noisy to give an answer ([why](docs/parking/PARKING_STUDIED_NOT_MODELLED.md)).

The tool has a shared "Wisconsin today" page and four pages for each reform: Summary, Where (county, municipality and legislative district maps), How sure (the tests, the sensitivities, and how much each assumption moves the result), and Brief (a one-page printable policy analysis). The browser runs no model. It reads precomputed results that the scripts in this repository build from public data.


## Quick start

You need Python 3.12+ and Node.js 20+. No account, key or data download is needed to run the tool or the tests: the tool reads the results committed in `ui/public/`.

| Step | Command | What it does |
| --- | --- | --- |
| Setup | `bash scripts/setup.sh` | Installs Python dependencies into `.venv` with [uv](https://docs.astral.sh/uv/) (installs uv if missing) and the tool's npm packages in `ui/` |
| **Run the tool** | `bash scripts/run_tool.sh` | Rebuilds the JSON bundle from the adopted model outputs (when `data/processed/model_run/` exists), builds `ui/`, and serves it at http://127.0.0.1:4173/. If port 4173 is taken, set another: `PORT=4199 bash scripts/run_tool.sh` |
| Test  | `bash scripts/test.sh` | Offline unit tests of parsing, classification, matching, and contracts, then the Python dependency licence check (`scripts/check_python_licenses.py`; fails on any licence outside the permissive allowlist; no exceptions since the geometry was rewritten without GEOS/PROJ on 2026-11-02, see [DISCLOSURES](docs/DISCLOSURES.md#dependency-licenses)) |
| Test the tool | `bash scripts/test_ui.sh` | Bundle tests (reconciliation, lower ≤ central ≤ upper, bundle = reference CSVs, missing ≠ 0), npm licence check, type check, build, and Playwright smoke tests (desktop and mobile Chromium). In a fresh clone one bundle test, `test_bundle_is_current`, is skipped: the bundle's run id is a hash of its input files, and only a full rebuild with the data builds on disk (about 1.7 GB) can confirm that the committed bundle is current |

## Rebuild every number from public data

Every result can be rebuilt from raw public sources by script. [docs/REBUILD.md](docs/REBUILD.md) gives the order for the baseline and each reform. A full rebuild downloads about 1.7 GB and takes several hours. A free Census API key is needed for a few steps (see "Environment" below). Each download records its URL, date and SHA-256 checksum.

## Use it for another state

The method is the same for any state. The reform effects are measured in other states and cities, so they carry over unchanged. Only the target state's own inputs change: its Census permit counts (baseline and middle housing), its single-family homes, home values and incomes from the American Community Survey (ADUs), and its qualifying rail stations from the National Transit Map (TOD). Today the scripts are set up for Wisconsin. Running another state means pointing those input steps at that state, then rebuilding as in [docs/REBUILD.md](docs/REBUILD.md).

## Data

Every input is public and fetched by script. The main sources are:
- the Census Building Permits Survey (baseline, middle housing and its comparison places);
- the American Community Survey, Population Estimates and TIGER/Line files (homes, places, maps and legislative districts);
- statewide ADU permit counts from the seven states with statewide ADU laws (California, Washington, Oregon, Massachusetts, Rhode Island, Maine and Utah);
- local permit, parcel and zoning records from the 11 places that rezoned land near rail stations, and the federal National Transit Map (TOD).

Wisconsin city ADU permit records and coded local ADU rules were used during development only. They appear in the tool for context only and feed no result. Sources, licences, access dates and cleaning steps are in [Data Provenance](docs/DATA_PROVENANCE.md). Raw and large datasets are not committed; see [data/README.md](data/README.md).

## Documentation

- [Model and Assumptions Overview](docs/paper/MODEL_AND_ASSUMPTIONS_OVERVIEW.md): the method, assumptions, tests and limits.
- [Assumptions Detail](docs/paper/ASSUMPTIONS_DETAIL.md): the full text of every assumption.
- [Policy Scenario Comparison](docs/POLICY_SCENARIO_COMPARISON.md): the reforms side by side.
- [Slide deck (PDF)](docs/deck/MISSING_MIDDLEWARE_SLIDES.pdf): the 30-slide presentation.
- [Demo video](https://youtu.be/p3DwE1oS6CA): a walk-through of the tool.
- [Data Provenance](docs/DATA_PROVENANCE.md): sources, licences and cleaning steps.
- [Disclosures](docs/DISCLOSURES.md): AI tools, models, external services and dependency licences.
- [Rebuild order](docs/REBUILD.md): how to rebuild every result from raw public data.
- [Development record](docs/MODEL_AND_ASSUMPTIONS.md): the dated history of every model choice and test. It is not the submitted Model and Assumptions Overview.

## Environment

Environment: macOS or Linux with Python 3.12+, Node.js 20+ for the tool, and internet access for the build steps. The Playwright tests use an installed Chromium (`cd ui && npx playwright install chromium` if none is present). No secrets are required; a free Census API key is needed only for the raw-data steps named below. `pdftotext` (poppler) is only needed for the optional Howard fallback adapter.

Environment variables go in a local `.env` file, which git ignores (so do `.env.example` and every other `.env.*` file). The only one is `CENSUS_API_KEY`, free from https://api.census.gov/data/key_signup.html. Running the tool and rebuilding its bundles from committed files need no key. Some raw-data rebuild steps do: `scripts/fetch_baseline_bakeoff.py` (baseline range), `scripts/build_adu_predictive_panel.py` (ADU "where" view), `scripts/fetch_middle_tracts.py`, `scripts/fetch_adu_place_variables.py` and `scripts/fetch_samples.py`. Scripts don't load `.env` themselves: run `set -a; source .env; set +a` first.

## Developer commands

The commands below rebuild single parts, or were used only during development. Rows marked "development only" feed no result.

| Step | Command | Notes |
| ----- | ------- | ----- |
| TOD reform | (same command) | The TOD reform is at http://127.0.0.1:4173/#/tod/ (pick it in the header). Its bundle rebuilds from committed files with `uv run python scripts/build_tod_bundle.py`. The full rebuild from raw sources (study places, station model, the law's district, edge test, scenario lines) is in [docs/REBUILD.md](docs/REBUILD.md#tod-option-d-the-tools-lines) |
| Middle housing | (same command) | Its bundle rebuilds from committed files with `uv run python scripts/run_middle_wisconsin.py` then `uv run python scripts/build_middle_bundle.py`. Raw inputs: `uv run python scripts/fetch_middle_inputs.py`; full order in [docs/REBUILD.md](docs/REBUILD.md#middle-housing) |
| Shared baseline | — | Rebuild order (bake-off, range rounds, `build_housing_baseline.py`) in [docs/REBUILD.md](docs/REBUILD.md#shared-all-housing-baseline-v4) |
| Parking (not in the tool) | — | Studied, not modelled; taken off the tool on 2026-11-12. The research rebuild order is in [docs/parking/REBUILD.md](docs/parking/REBUILD.md); the tool with parking is preserved at git tag `parking-ui-before-removal-2026-11-12`. |
| Build the tool's data bundle | `uv run --all-extras python scripts/build_ui_bundle.py` | Writes `ui/public/runs/<run_id>/` (about 4.0 MB, 14 files) from `reference/adu_model_*.csv`, the unknown-rules and district tables, the baseline, coverage and rule tables and `data/processed/`; copies the simplified district outlines into the bundle; the run id is a hash of the inputs. Run it last in the ADU rebuild order |
| ADU rebuild order | `uv run python scripts/fetch_legislative_districts.py` (once) → `uv run python scripts/build_wi_baseline.py` → `uv run python scripts/run_pooled_revision.py` (about 3.5 minutes) → `uv run python scripts/run_adu_placebo.py` → `uv run python scripts/run_adu_model.py` → `uv run python scripts/run_baseline_only_effects.py` → `uv run python scripts/run_unknown_rules_variants.py` → `uv run python scripts/build_district_allocation.py` → `uv run python scripts/run_gate5_checks.py` | The fetch downloads the 2024 Assembly and Senate districts (LTSB) and the 2020 Census blocks (291 MB) into `data/raw/`. Then: the main run; the three unknown-rules runs; the district allocation; the self-check tables. Then rebuild the bundle (row above). See [docs/gate5/MODEL_CHECKS.md](docs/gate5/MODEL_CHECKS.md) |
| Develop the tool | `cd ui && npm run dev` | Live-reloading dev server at http://127.0.0.1:5173/ |
| Fetch map outlines | `bash scripts/fetch_map_outlines.sh` | Downloads the 2024 Census cartographic boundary files (about 13 MB, shoreline-clipped) that the map draws; needed only to rebuild the bundle |
| Build statewide foundation | `uv run python scripts/build_foundation.py` | Downloads about 270 MB of public Census files (no API key) into `data/raw/` and builds `data/processed/foundation/` |
| Build Madison permits (development only) | `uv run python scripts/build_madison_permits.py --fetch` | About 40 minutes the first time; omit `--fetch` to rebuild from cache |
| Build comparison-city permits (development only) | `uv run python scripts/build_comparison_permits.py --fetch` | Sun Prairie (Pleasant Prairie dropped 2026-12-11: its portal's robots.txt bars the report path) |
| Rebuild local ADU rule tables | `uv run python scripts/build_reference_rules.py reference reference data/processed/adu_mention_scan` | Needs `uv run python scripts/scan_adu_mentions.py` first (network) |
| Build California BPS (comparison state) | `uv run python scripts/build_ca_bps.py` | Census BPS for California 2010–2025, for the California comparison study |
| ADU review map (development) | `uv run python scripts/build_gate2_review_map.py` | Writes `data/processed/review/gate2_map.html`; needs the builds above |
| Refresh the SBOM | `bash scripts/export_sbom.sh` | Exports GitHub's dependency-graph SBOM (SPDX 2.3 JSON, same as Insights → Dependency graph → Export SBOM) to [`sbom/sbom.spdx.json`](sbom/sbom.spdx.json); needs the GitHub CLI signed in |

## License

This project is licensed under the **Apache License 2.0** (see [LICENSE](LICENSE)). We chose it because its express patent grant makes the tool safe to adopt or build into other software. Every dependency is also permissively licensed (see [Disclosures](docs/DISCLOSURES.md#dependency-licenses)).

## Team

**Missing Middleware**

- Ryan O'Connell, Host of How To ADU, Chapter Lead for YIMBY Action.

Built with AI assistance from Claude (Anthropic), a large language model. Claude is a tool, not a team member; see [Disclosures](docs/DISCLOSURES.md#ai-assisted-code-generation).
