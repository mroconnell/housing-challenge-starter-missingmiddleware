# ADU: hand-collected and hand-typed data, against the organisers' answer

Written 2026-12-10 at Ryan's request, relayed by the coordinator. **No tool change until Ryan picks.**

## The organisers' answer, and Ryan's rule

- **The organisers' rule.** Manual collection can't be a direct input to the final tool. Their three options:
  1. **Rehost:** do this where the terms allow, naming the original source, access date and terms.
  2. **Find a scripted alternate source.**
  3. **Development only:** use the data to validate or calibrate, and describe that use in the Model & Assumptions Overview.
- **Ryan's rule.** If an item is not essential, use it for development only: cite it, but keep it out of the tool's main function. Sensitivity and assumption pages may cite it. If it is essential, pick one of the three options.

Sources: `docs/DATA_COMPLIANCE.md` (fixes F2, F3; owner decisions D1, D3, D6), `docs/adu/DATA_RULES_CHECK.md`, and the engine inputs in `scripts/run_pooled_regression.py`, `run_pooled_revision.py`, `run_adu_model.py` and `build_wi_baseline.py`.

## A. Essential: these feed the ADU range (8,055 to 13,666 extra ADU permits, Years 1–5)

| # | Item | Source and terms | How it gets in today | Option that fits | What changes |
| ---: | --- | --- | --- | --- | --- |
| 1 | Washington ADU counts (`SERIES`) | OFM permits workbook, ADU column; public domain | Typed from the XLSX | **2, scripted:** fetch and read the official XLSX | Nothing expected (same numbers, read by code) |
| 2 | Oregon ADU counts (`SERIES`) | DLCD HB 4006 report PDFs; "copyright not evaluated" | Typed; a pdftotext parser already reads the same PDFs | **2, scripted:** fetch the PDFs and parse them in the build | Nothing expected |
| 3 | Utah ADU counts (`SERIES`) | DWS Moderate Income Housing report PDFs; utah.gov allows personal or informational use, no open licence | Parsed by a regex script kept in a scratchpad, then typed | **2, scripted:** move the parser into the repo and fetch the PDFs | Nothing expected |
| 4 | Maine ADU count (`SERIES`) | MOCA 2025 summary PDF; "all rights reserved" footer | Typed; www.maine.gov refuses scripts, the official mirror hosts answer | **2, scripted:** fetch from the official mirror host (mobile.maine.gov) and parse | Nothing expected. If the mirrors close, the fallback is option 3 (see C) |
| 5 | Vermont, Chittenden County ADU inventory (`SERIES`) | CCRPC ArcGIS layer; no licence stated | One aggregate query, typed | **2, scripted:** put the query in the build | Nothing expected |
| 6 | Massachusetts ADU counts (`SERIES`) | EOHLC ADU Tracker CSV; Mass.gov terms: public record, fair use allowed for research | Typed; mass.gov and Tableau both refuse scripts | **1, rehost:** Ryan downloads the CSV once; we publish it with its date and checksum, crediting EOHLC; the build reads the copy | Nothing if rehosted. If not: see C |
| 7 | Rhode Island ADU counts (`SERIES`) | EOH annual ADU report; ri.gov allows copying with credit | Typed; ri.gov refuses scripts | **1, rehost**, as for Massachusetts | Nothing if rehosted. If not: see C |
| 8 | Seattle ADU series (one of the five cities in the model) | OPCD 2024 ADU Annual Report, Exhibit 10 (the PDF is fetched by script) | Table values typed into `other_cities.py` | **2, scripted:** parse Exhibit 10 from the fetched PDF. Fallback: the city's open permit data (already fetched as a cross-check) | Nothing if parsed. Switching to permit data would move Seattle's counts a little |
| 9 | Census 2020 place-code files | Census Bureau; public domain | Downloaded by hand into `data/raw/` | **2, scripted:** add a fetch step from census.gov | Nothing |
| 10 | Portland, Denver and Minneapolis demolition permits (median-path side line) | City open data | Downloaded once, with no fetch step | **2, scripted:** add fetch steps (the permits are already fetched) | Nothing expected |

## B. Hand-coded law: an analysis step, not data collection

| # | Item | Source | Role | Suggested handling |
| ---: | --- | --- | --- | --- |
| 11 | Wisconsin ADU rules, 37 places (`wi_adu_rules.csv`) | Official ordinance text, URL on every row | Sets the current-law rate groups behind the 786 baseline, and the "rules not known" split | Keep. Reading the law is the team's own analysis; the coded table is team-made (Apache-2.0) and already published. Owner decision D6 already accepted it as a documented manual step. |
| 12 | Archived California ordinances (73 places) and state law dates and provisions | Statutes, session laws, Wayback copies | California rule groups; law years for every state | Same as 11 |

Ryan may want the organisers to confirm that coding public law by hand counts as analysis. I'd ask only if he wants certainty.

## C. Development only: not needed for the main numbers

| # | Item | Use today | Status |
| ---: | --- | --- | --- |
| 13 | New Hampshire conversions proxy | Descriptive table only | Already outside the model |
| 14 | Honolulu and Montgomery County counts | Fake-set feasibility count only | Already outside the model |
| 15 | Bozeman, Tucson, Phoenix, Colorado Springs, Portland ME (news and city figures) | Descriptive tables | Already outside the model |
| 16 | CCI ADU Scorecard (blocked to scripts) | Cross-checks of California ordinance coding | Validation only |
| 17 | Green Bay and Kaukauna reports (archive copies; city sites block scripts) | Wisconsin rules-versus-activity check | Validation only |
| 18 | IPEDS HD2023 (downloaded by hand) | Madison-like place screen | Side line only; scriptable from NCES if kept |
| 19 | Pew and Mercatus reports | Cited on the Why and How sure pages | Citations, allowed |

## D. Already scripted: Wisconsin permit inputs (for the audit)

These set the current-law rates where a place has its own records. Each is fetched by code from the city's own site, with no manual step.

| Place | Fetch | Source and licence |
| --- | --- | --- |
| Milwaukee (permit candidates, `reference/adu_ask_why_findings.csv` row 17) | `scripts/build_wi_baseline.py --fetch` downloads `buildingpermits.csv` and `mprop.csv` | data.milwaukee.gov; CC-BY (`DATA_COMPLIANCE.md`: all checks pass) |
| Madison | `scripts/build_madison_permits.py --fetch` (SSRS report export) | City of Madison; site terms not checked (owner D1, D3) |
| Pleasant Prairie | SmartGov report export by script (`missing_middleware/permits/pleasant_prairie.py`) | Village of Pleasant Prairie; terms not checked (D1, D3) |
| Sun Prairie | Power BI querydata API by script | City of Sun Prairie; terms not checked (D1, D3) |
| Fitchburg | `scripts/build_wi_baseline.py --fetch` (city Excel reports) | City of Fitchburg; no licence stated (D1) |

They meet the automatic-fetch rule. The remaining gap is that the Madison, Pleasant Prairie, Sun Prairie and Fitchburg terms are unrecorded, which is already owner item D1.

**Utah and Maine (audit note).** Their terms don't allow rehosting, so the plan scripts both from the official source (items 3 and 4) and never rehosts them. If Maine's official mirror hosts stop answering scripts, Maine moves to development only. It is not rehosted.

## If rehosting Massachusetts and Rhode Island is not allowed

They would move to development only (cited on How sure, not in the model). Same model, refitted without them:

| Model learns from | Typical adoption | 90% range | Test states |
| --- | ---: | --- | ---: |
| All 8 states (today) | 10,492 | 8,055 to 13,666 | 7 |
| Without MA and RI | 10,453 | 7,391 to 14,782 | 5 |

Units: extra ADU permits in Wisconsin over Years 1–5. The low side line, "Like OR & RI", would become Oregon alone: 5,581. Source: `scripts/run_adu_drop_states.py` → `reference/adu_drop_states.csv`.

## Recommendation (Ryan's call)

- **Items 1–5 and 8–10:** script them. These are code changes with no change expected in the numbers. Each goes to the audit before it lands.
- **Items 6–7:** rehost. Mass.gov and ri.gov terms allow it with credit. Ryan downloads each file once in a browser, and we record the source, date, checksum and terms.
- **Items 11–12:** keep as documented analysis.
- **Items 13–19:** label them "development only" in the Model & Assumptions Overview.
