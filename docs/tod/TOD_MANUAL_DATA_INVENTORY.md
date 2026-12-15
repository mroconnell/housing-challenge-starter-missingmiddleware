# TOD and tool shell: hand-collected or hand-typed data (2026-12-10)

This applies the contest organizers' answer (2026-12-10): no undocumented manual steps; manual data may be rehosted
if terms allow, replaced by a scripted source, or used for development only. Checked on main at e4bb84d8.

## 1. Essential to TOD's main numbers (the range 4,184-16,288 and the side lines on the chart)

| # | Item | What it is | Source and terms | Effect if removed | Fitting option |
|---|---|---|---|---|---|
| E1 | Hand check of every lot with 100+ new homes (`reference/tod_hand_check_corrections.csv`) | People read public permit records, county property records and news or listing pages to fix wrong unit counts and duplicates. 5,371 lot rows: 3,929 come from written rules (New York, Philadelphia) and 1,442 from notes entered by hand | Team-made, from public records and public web pages. Committed, so the tool reads it automatically. The 1,442 hand notes stay local because they name addresses | Central 10,028 becomes 10,717 extra homes, Years 1-5 (+689, +6.9%); the range would move about as much | **Option 1, already in place:** it is our own data, published in the repository, and the method is documented. To close the gap: commit a short note listing each evidence type and how it was checked, and keep the rule rows scripted. Or **option 3**: drop it and use the raw counts (10,717) |
| E2 | Reform dates and before and after windows for the 11 places | Typed into the code from each city's ordinances and plans | Public law. Most documents are fetched by script (`fetch_tod_case_documents.py`). Austin and Chicago block scripts (HTTP 403), so they are cited by URL; no number is read from them | Without them there is no effect at all | Facts from public law, not collected data. **Keep, documented.** No change |

## 2. Shown in the tool, but not part of the main numbers

| # | Item | Where it is used | Source and terms | Fitting option |
|---|---|---|---|---|
| S1 | Milwaukee and Madison zoning rule tables (`reference/tod_zoning_rules_*.csv`) | "Today" density screens, the per-acre sensitivity, the Madison test. Not the range: Wisconsin lot acres come from parcels | Coded from the two cities' public zoning codes; the code documents are fetched by script | Coding public law. **Keep, documented** |
| S2 | Agency opening years for stations Wikidata and the stop layers leave blank: `reference/tod_stop_grade_opening_handcoded.csv` and the `LINE_CODES` list in `scripts/run_tod_causal_line_age.py` | The two "new transit lines" 2×2 readings (1,732 and, minus the growth before the reforms, 724 extra homes, Years 1–5) and the line-age what-if (893). Not the range. Update 2026-12-15: in the 2×2, the CSV now feeds only Honolulu, which is not in the 9 places. But `LINE_CODES` dates whole cells: Charlotte's 9 rezoned new-line stops, and 5 new-line stops not rezoned (3 of Denver's 4, Austin's 1 and 1 of Charlotte's 11) | Agency web pages | **Done 2026-12-15 (option 3):** the two 2×2 readings left the Summary chart. They are labelled checks on How sure, with the same numbers. The line-age what-if (893) was never on the chart; it is now labelled a check on How sure too |

## 3. Development only (no tool number)

| # | Item | Source and terms | Status |
|---|---|---|---|
| D1 | CBRE cap rate (1 figure) and IREM expenses and rents (2 figures), typed into `run_tod_model.py` | PDFs downloaded by hand; copyrighted (CBRE copy on a third-party site; IREM ©). Cannot be rehosted | Feeds only `tod_model_feasibility.csv` (method B diagnostics). Not in the tool. Already option 3; should be described as such in the Model and Assumptions overview |
| D2 | Austin plan PDFs in the owner's working folder | Saved by hand; 3 of 9 were error pages | Not used by anything |

## 4. Tool shell

- No hand-typed data. Every number on the screens comes from a bundle or a reference file.
- One typed constant, `ALL_HOUSING_BASELINE_2027_2031 = 118148` in `ui/src/range.ts`. It is checked by tests against the shared baseline file.

## 5. Audit's two checks

- **MPROP CC BY attribution: not shown in the tool.** Nothing on any screen credits the City of Milwaukee's property file or zoning map, though both are CC BY. Other CC BY inputs are not credited on screen either: the National Transit Map (CC BY 3.0 US), Denver (CC BY 3.0) and Salt Lake (CC BY 4.0). They are credited only in `docs/DATA_PROVENANCE.md`. Fix needed: an attribution line in the tool (Ryan's OK).
- **Lot-level tables: one is committed.** `reference/tod_hand_check_corrections.csv` and `tod_hand_check_evidence.csv` have one row per checked lot. Each row is keyed by our lot row number, not a parcel id, and gives recorded and corrected homes. No parcel ids, addresses or names. But a row number joined to the public parcel files could identify the lot. No other committed TOD file or bundle has lot rows.

## 6. Stale text found while checking

- A TOD bundle note (sensitivity "Milwaukee's apartments as the Census published them") said "the main case uses the city's property file instead". **Fixed 2026-12-15:** under baseline v6 the main case is Census as published, so that what-if equalled the main case (60.6 against 60.6 near-stop homes, Years 1–5). It was dropped from the model and the tool. How sure's current-law trace line now says "Census building permits as published".
