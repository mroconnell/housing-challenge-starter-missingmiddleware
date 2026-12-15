# ADU: hand-collected and hand-typed data, against the organisers' answer

Written 2026-12-10 at Ryan's request, relayed by the coordinator. **No tool change until Ryan picks.**

## The organisers' answer, and Ryan's rule

- **The organisers' rule.** Manual collection can't be a direct input to the final tool. Their three options:
  1. **Rehost:** do this where the terms allow, naming the original source, access date and terms.
  2. **Find a scripted alternate source.**
  3. **Development only:** use the data to validate or calibrate, and describe that use in the Model & Assumptions Overview.
- **Ryan's rule.** If an item is not essential, use it for development only: cite it, but keep it out of the tool's main function. Sensitivity and assumption pages may cite it. If it is essential, pick one of the three options.

Sources: `docs/DATA_COMPLIANCE.md` (fixes F2, F3; owner decisions D1, D3, D6), `docs/adu/DATA_RULES_CHECK.md`, and the engine inputs in `scripts/run_pooled_regression.py`, `run_pooled_revision.py`, `run_adu_model.py` and `build_wi_baseline.py`.

## Done 2026-12-11: items 1–10 are scripted

Ryan's rule (2026-12-11): "The model and tool cannot depend on data that is not fetched programatically". Items 1–4 and 6–10 below are now fetched and parsed by script; item 5 (Vermont) left the model on 2026-12-10. Run `uv run --all-extras python scripts/build_state_series.py --fetch`. Results and the two inputs that moved: [SCRIPTED_FETCH_RESULTS.md](SCRIPTED_FETCH_RESULTS.md). Massachusetts (item 6) is the one host that still refuses scripts; the build tries it first and falls back to the rehosted copy, checked by its SHA-256.

The table below is the plan as written on 2026-12-10.

## A. Essential: these feed the ADU range (8,055 to 13,666 extra ADU permits, Years 1–5, as of 2026-12-10)

| # | Item | Source and terms | How it gets in today | Option that fits | What changes |
| ---: | --- | --- | --- | --- | --- |
| 1 | Washington ADU counts (`SERIES`) | OFM permits workbook, ADU column; public domain | Typed from the XLSX | **2, scripted:** fetch and read the official XLSX | Nothing expected (same numbers, read by code) |
| 2 | Oregon ADU counts (`SERIES`) | DLCD HB 4006 report PDFs; "copyright not evaluated" | Typed; a pdftotext parser already reads the same PDFs | **2, scripted:** fetch the PDFs and parse them in the build | Nothing expected |
| 3 | Utah ADU counts (`SERIES`) | DWS Moderate Income Housing report PDFs; utah.gov allows personal or informational use, no open licence | Parsed by a regex script kept in a scratchpad, then typed | **2, scripted:** move the parser into the repo and fetch the PDFs | Nothing expected |
| 4 | Maine ADU count (`SERIES`) | MOCA 2025 summary PDF; "all rights reserved" footer | Typed; www.maine.gov refuses scripts, the official mirror hosts answer | **2, scripted:** fetch from the official mirror host (mobile.maine.gov) and parse | Nothing expected. If the mirrors close, the fallback is option 3 (see C) |
| 5 | Vermont, Chittenden County ADU inventory (`SERIES`) | CCRPC ArcGIS layer; no licence stated | One aggregate query, typed | **2, scripted:** put the query in the build | Nothing expected |
| 6 | Massachusetts ADU counts (`SERIES`) | EOHLC ADU Tracker CSV; Mass.gov terms: public record, fair use allowed for research | Typed; mass.gov and Tableau both refuse scripts | **1, rehost** (owner decision 2026-12-10: the Mass.gov terms treat posted material as public record, usable for most purposes) | Nothing |
| 7 | Rhode Island ADU counts (`SERIES`) | EOH annual ADU report; ri.gov allows copying with credit | Typed; ri.gov refuses scripts | **1, rehost**, as for Massachusetts | Nothing if rehosted. If not: see C |
| 8 | Seattle ADU series (one of the five cities in the model) | OPCD 2024 ADU Annual Report, Exhibit 10 (the PDF is fetched by script) | Table values typed into `other_cities.py` | **2, scripted:** parse Exhibit 10 from the fetched PDF. Fallback: the city's open permit data (already fetched as a cross-check) | Nothing if parsed. Switching to permit data would move Seattle's counts a little |
| 9 | Census 2020 place-code files | Census Bureau; public domain | Downloaded by hand into `data/raw/` | **2, scripted:** add a fetch step from census.gov | Nothing |
| 10 | Portland, Denver and Minneapolis demolition permits (median-path side line) | City open data | Downloaded once, with no fetch step | **2, scripted:** add fetch steps (the permits are already fetched) | Nothing expected |

## B. Coded law: an analysis step, not data collection

| # | Item | Source | Role | Suggested handling |
| ---: | --- | --- | --- | --- |
| 11 | Wisconsin ADU rules, 37 places (`wi_adu_rules.csv`) | Official ordinance text, URL on every row | Sets the current-law rate groups behind the baseline (793 permits since 2026-12-11), and the "rules not known" split | Keep. The rows were coded by AI helpers from the cited ordinance text and are recorded as cited assumptions, each with its URL (owner decision D6). The coded table is team-made (Apache-2.0) and already published. |
| 12 | Archived California ordinances (73 places) and state law dates and provisions | Statutes, session laws, Wayback copies | California rule groups; law years for every state | Same as 11 |

Ryan may want the organisers to confirm that coding public law counts as analysis. I'd ask only if he wants certainty.

**Open under Ryan's "everything scripted" rule (2026-12-10).** The law tables in items 11–12 were coded by AI helpers reading the law, not by a script. The project's session records confirm it: `wi_adu_rules.csv` was added in commit d060ad48 (2026-10-24) by this ADU session's helpers, and the California ordinance tables likewise. **Ryan's ruling (2026-12-10):** keep law timing, publish the law tables in the repo, and cite where each date came from, preferably published research. Matching each date to a published source is under way.

## C. Development only: not needed for the main numbers

| # | Item | Use today | Status |
| ---: | --- | --- | --- |
| 13 | New Hampshire conversions proxy | Descriptive table only | Already outside the model |
| 14 | Honolulu and Montgomery County counts | Fake-set feasibility count only | Already outside the model |
| 15 | Bozeman, Tucson, Phoenix, Colorado Springs, Portland ME (news and city figures) | Descriptive tables | Already outside the model |
| 16 | CCI ADU Scorecard (blocked to scripts) | Cross-checks of California ordinance coding | Validation only |
| 17 | Green Bay and Kaukauna reports | **Correction 2026-12-10: not validation only.** Both are fetched by script: Green Bay from the city's own Archive Center since 2026-12-11 (Internet Archive copies before; all 39 files byte-identical), Kaukauna from Municode Meetings with OCR (`scripts/build_wi_more_cities.py --fetch`). Green Bay joins the rule-group pools that set current-law rates (`reference/wi_measured_permits_2022_2025.csv`), so it feeds the baseline; Kaukauna is measured but left out of the pools. See section D | Scripted from the authoritative source (the archive-copy question is closed) |
| 18 | IPEDS HD2023 (downloaded by hand) | Madison-like place screen | Side line only; scriptable from NCES if kept |
| 19 | Pew and Mercatus reports | Cited on the Why and How sure pages | Citations, allowed |

## D. Already scripted: Wisconsin permit inputs (for the audit)

These set the current-law rates where a place has its own records. Each is fetched by code from the city's own site, with no manual step.

| Place | Fetch | Source and site terms (read 2026-12-10) |
| --- | --- | --- |
| Milwaukee (permit candidates, `reference/adu_ask_why_findings.csv` row 17) | `scripts/build_wi_baseline.py --fetch` downloads `buildingpermits.csv` and `mprop.csv` | data.milwaukee.gov; CC-BY (`DATA_COMPLIANCE.md`: all checks pass) |
| Madison | `scripts/build_madison_permits.py --fetch` (SSRS report export) | [Conditions](https://www.cityofmadison.com/policy/conditions): site data is public information and may generally be copied or distributed. [Data policy](https://www.cityofmadison.com/policy/data): no licence, no accuracy guarantee. No bot ban |
| Pleasant Prairie | **Dropped 2026-12-11 (owner).** robots.txt on `vlg-pleasantprairie-wi.smartgovcommunity.com` disallows `/Public/ReportsView`, the report the script read | No longer fetched or used |
| Sun Prairie | Power BI querydata API by script | [Copyright page](https://www.cityofsunprairie.com/site/copyright): "all rights reserved", no reuse grant. No bot ban (robots.txt asks for a 10-second crawl delay). Power BI public reports fall under Microsoft's terms |
| Fitchburg | `scripts/build_wi_baseline.py --fetch` (city Excel reports) | [Copyright page](https://www.fitchburgwi.gov/site/copyright): "all rights reserved", no reuse grant. No bot ban (10-second crawl delay) |

**Seven more places are measured** (`reference/wi_measured_permits_2022_2025.csv`): Howard, Verona, Waunakee, Kaukauna, Watertown, Neenah and Green Bay. All are fetched by `scripts/build_wi_more_cities.py --fetch` (plain HTTP). All but Kaukauna join the rule-group pools, so their permit counts set the group rates behind the baseline (793 permits since 2026-12-11). Their terms and robots.txt were checked on 2026-12-11 under the contest rules (TERMS_CHECK.md); all pass. De Pere was dropped that day (terms allow personal use only). Green Bay is fetched from the city's own Archive Center (Internet Archive copies until 2026-12-11), Kaukauna from Municode Meetings.

- **All five are fetched by script, which meets the automatic-fetch rule.**
- **None is rehosted.** Raw files stay in git-ignored `data/raw/`, and only team-made counts are published.
- **Madison's terms allow copying.** Sun Prairie and Fitchburg reserve their rights, which the contest rules allow for a live fetch (owner 2026-12-11). Publishing derived counts with credit is the same practice as for every other source.
- **The Madison floor, 0.2345.** The value is typed into `reference/adu_model_params.json`. Its inputs come from scripts: 40 second-home units over 2022–2025 (`reference/madison_adu_permits_by_year.csv`, category `second_home_sf_lot`, rechecked today: 40) ÷ 213.168 thousand home-years (ACS) ÷ 0.8. A test that recomputes it from those files would close the gap. That is a code change, so it needs Ryan's OK.

**Utah and Maine (audit note).** Their terms don't allow rehosting, so the plan scripts both from the official source (items 3 and 4) and never rehosts them. If Maine's official mirror hosts stop answering scripts, Maine moves to development only. It is not rehosted. **Maine check (2026-12-10):** robots.txt on mobile.maine.gov and www11.maine.gov bars only development, stats and search paths, not the MOCA files. The [maine.gov policies](https://www11.maine.gov/portal/policies/) say nothing on automated access; content is "all rights reserved", with no reuse grant. So a script may fetch the file, but it can't be rehosted.

## If rehosting Massachusetts or Rhode Island is not allowed

They would move to development only (cited on How sure, not in the model). Same model, refitted without them:

| Model learns from | Typical adoption | 90% range | Test states |
| --- | ---: | --- | ---: |
| All 8 states (today) | 10,492 | 8,055 to 13,666 | 7 |
| Without MA and RI | 10,453 | 7,391 to 14,782 | 5 |
| Without MA only (RI rehosted) | 10,695 | 8,019 to 14,263 | 6 |

Units: extra ADU permits in Wisconsin over Years 1–5. The low side line, "Like OR & RI", would become Oregon alone: 5,581. Source: `scripts/run_adu_drop_states.py` → `reference/adu_drop_states.csv`.

## Recommendation (Ryan's call)

- **Items 1–5 and 8–10:** script them. These are code changes with no change expected in the numbers. Each goes to the audit before it lands.
- **Item 7 (Rhode Island):** rehost. ri.gov allows copying with credit.
- **Item 6 (Massachusetts):** rehost, crediting EOHLC. Ryan decided this on 2026-12-10, after the audit's note that "fair use for research" alone is not a licence to republish. His reading: the counts are posted public records, which the Mass.gov terms treat as usable for most purposes. The development-only range (8,019 to 14,263) stays as a record only.
- **Items 11–12:** keep as documented analysis.
- **Items 13–19:** label them "development only" in the Model & Assumptions Overview.

## How each change lands (audit conditions)

- **Scripted replacements (items 1–5, 8–10).** Each new fetch is checked row by row against today's typed values. Any difference goes to the audit and Ryan before merge.
- **Seattle.** The fallback to the city's permit data would change the counts, so it needs Ryan's OK.
- **Coded law.** The Model & Assumptions Overview names it as a documented step. Under the 2026-12-10 rule it is an open item (section B).

## Download plan (one-time browser downloads)

Only two files need a person, because both sites refuse scripts. Everything else is fetched by code.

| # | File | Where | Use |
| ---: | --- | --- | --- |
| D1 | Rhode Island EOH, 4th annual ADU report (2026), with Attachment 3 (counts 2021–2025) | housing.ri.gov, ADU report page | Rehost (item 7) |
| D2 | Massachusetts EOHLC ADU Tracker CSV, `ADUSurvey2026Midyear_DownloadableComposite.csv` | https://www.mass.gov/files/csv/2026-08/ADUSurvey2026Midyear_DownloadableComposite.csv | Rehost (item 6) |

For each file:
- record the URL, download date, byte size and SHA-256;
- store a copy in the repository's published-data folder;
- the build tries the official URL first and falls back to the stored copy.


## E. Every host the ADU scripts fetch from (checked 2026-12-10)

Found by searching every ADU fetch script and loader for URLs (`missing_middleware/permits`, `missing_middleware/comparison`, `scripts/build_*`), after the audit noted that 8 Wisconsin places had been missed. Hosts already covered above are not repeated. Four hosts were not in this inventory:

| Host | What it supplies | Use | Note |
| --- | --- | --- | --- |
| docs.google.com (BuildinganADU.com sheet) | California ADU permits by city, 2012–2019, compiled from HCD | Model (stage 1) | A third party's copy of state data. Needs a check against HCD's own files, or a rehost decision |
| app.powerbigov.us and its usgovcloudapi.net back end | Sun Prairie permit report | Model (current-law baseline) | Scripted, but through a Power BI query, not a file download |
| efiles.portlandoregon.gov, minneapolis2040.com | City law dates for Portland and Minneapolis | Coded law (section B) | Read to code dates |
| statecourtreport.org, urbandisplacement.org, ternercenter.berkeley.edu, state legislature sites | Law and ordinance coding | Coded law (section B) | Read only |

**Ten Wisconsin permit adapters also have judgment tables in code, written by AI helpers, not by a script.** Each `JUDGMENTS` table is a yes/no on each candidate permit:
- the 8 places;
- Madison (`SECOND_HOME_JUDGMENTS`); Pleasant Prairie's table is no longer used (dropped 2026-12-11).

- **Who wrote them.** AI helpers (Claude sessions in this project) wrote these tables in Gate 2. Checked in this project's session records on 2026-12-10.
- **Why it matters.** Under Ryan's rule (2026-12-10), everything in the tool must be scripted, so these need a scripted rule or a dev-only switch. See [SOURCE_FAILURE_PLAN.md](SOURCE_FAILURE_PLAN.md), "Judgment tables".
