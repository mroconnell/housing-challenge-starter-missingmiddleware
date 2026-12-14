# Middle housing: hand-collected and hand-typed data (2026-12-10)

Contest rule (organizers' reply, relayed by Ryan 2026-12-10): the final tool must acquire its data automatically with no
undocumented manual steps. Options for manual data: (1) rehost if terms allow, (2) a scripted alternate source,
(3) development only (validation or calibration, described in the Model & Assumptions Overview).

**Short answer:** middle housing collects no data by hand. Every raw file is downloaded by a script with a logged URL
and checksum. What remains is a few **numbers typed into scripts** (derived from scripted data, or from research) and
**legal coding** (law dates and screens) typed from cited statutes.

## Raw data (all scripted, public)

| Data | Used for | Fetched by | Terms |
| --- | --- | --- | --- |
| Census Building Permits Survey, place files 2012–2025 | Core range (Test 1) | `scripts/fetch_middle_inputs.py` | Public domain |
| Census county adjacency 2023 | Core range (border screen) | `scripts/fetch_middle_inputs.py` | Public domain |
| ACS 2020–24 summary file, B25024 (single-family homes) | Core range (denominator, Wisconsin homes) | `scripts/fetch_samples.py` (shared) | Public domain |
| Shared all-housing baseline v5 | Current-law line, side lines | Baseline thread's scripts | Built from public data |
| California progress reports (HCD APR) | 5–6 unit share (26.6%); Test 6 | `scripts/fetch_ab2097_inputs.py` and others | California open data |
| Austin permits (Socrata) | Test 6 (townhouse factor) | `scripts/middle_test6_census_gap.py` | City open data |
| Minneapolis permits | Test 6 (townhouse factor) | scripted (see Test 6 script) | Copyright waived |
| Oregon PSU certified populations | Test 2 side check only (not in tool) | logged download | No use ban; PSU's report tables are CC BY 4.0 on PDXScholar (rechecked 2026-12-11) |
| Test 8 tract data | Post hoc check only (not in tool) | `scripts/fetch_middle_tracts.py`, `fetch_middle_towns.py` | Public domain |

## Numbers typed into scripts

| Item | Where | Feeds | Essential? | Fix |
| --- | --- | --- | --- | --- |
| First-year timing effects (OR −0.195, CA −0.298, VT +0.327; main 0.562, 0.047, 0.168) | `run_middle_wisconsin.py` `FIRST_YEAR` | Core range, Year 1 (about −21% of full size) | **Yes** | Scripted: rechecked 2026-12-10, Test 1's own method reproduces all three exactly. Compute them in the script instead of typing them. Numbers do not change. |
| 5–6 unit share band 7.2%–26.6% (midpoint 17%) | `run_middle_wisconsin.py` | Stronger-reform and add-on lines (How sure only) | No | Already from scripted sources (`middle_five_six_range.py`); read the band from its output instead of typing it. |
| Portland 5–6 share check, 3% | `run_middle_wisconsin.py`; bundle `portland_check` | How sure check only | No | Read it from the scripted Portland permits instead of typing it. Licence rechecked 2026-12-11: City of Portland open data is under the Public Domain Dedication and License (PDDL 1.0), so it passes the contest rules. |
| Townhouse factor ×2.25 (middle of ×1.5–×3) | `run_middle_wisconsin.py` | "With add-ons" line (How sure only) | No | Read from Test 6 output instead of typing. Calibration from scripted city data. |
| Ratio-method core +2,790 | `build_middle_bundle.py` | How sure bar | No | Compute in the script (from Test 1 log ratio and the 2–4 baseline) instead of typing. |
| "85 places reporting every year" | `build_middle_bundle.py` note | How sure note | No | Compute or drop. |

## Legal coding typed from research

| Item | Where | Feeds | Essential? | Note |
| --- | --- | --- | --- | --- |
| Law states, binding dates, before/after windows | `middle_test1_states.py` | Core range | **Yes** | Documented with statute citations (`docs/middle/CANDIDATES.md`, `TEST_PLAN_LOCKED.md`). A research assumption, not collected data; keep, and list it in the Model & Assumptions Overview. |
| Comparison screen: states and places with their own reforms | `middle_power_check.py` | Core range | **Yes** | Documented in `measurement/COMPARISON_STATE_REFORMS.md` and `CITIES.md`. Same treatment. |
| In/out list (reasons) | `reference/middle_in_out.csv` | Why page text | No | Hand-written text; counts from scripts. Documented display text. |
| Law-strength coding | `docs/middle/LAW_STRENGTH_CODING.md` | Not used in the tool's numbers | No | Linked as evidence only. |

## Recommendation

- **Essential items:** two, both fixable without changing a number. Compute the first-year timing in the script (scripted,
  option 2), and keep the legal coding as documented assumptions with citations.
- **Portland 3%:** passes (PDDL 1.0, rechecked 2026-12-11 under the contest rules as written); keep, read from the script.
- **Other typed numbers:** read from their scripts' outputs. No number changes.

## If a scripted source fails (for the shared check-and-flag, 2026-12-10)

| Source | If it is dropped | Range effect |
| --- | --- | --- |
| Census permits (BPS place files) | No middle housing estimate at all: every test uses them | Range cannot be built; show the flag and no range. A single missing year breaks the windows of the states that use it. |
| ACS B25024 single-family homes | No denominator for rates and no Wisconsin homes to apply them to | Range cannot be built. |
| Census county adjacency | Places next to Oregon and California re-enter the comparison pool | Range would change somewhat (not computed); flag it. |
| Shared baseline | Current-law line and the three side lines (1–4, 1–6, all sizes) go | 90% range unchanged (it does not use the baseline). |
| California progress reports | 26.6% end of the 5–6 share band goes | Range unchanged; How sure stronger-reform band would rest on the other sources only. |
| Austin, Minneapolis permits | Townhouse factor (×1.5–×3) cannot be rebuilt | Range unchanged; "with add-ons" How sure line goes. |

## Licence recheck under the contest rules (2026-12-11)

Standard (Ryan, 2026-12-11): a live-fetched source fails only if it bars scripts, forbids our use, is restricted or
personal data, or is rehosted without permission. "No licence stated" alone does not fail.

| Source | Result |
| --- | --- |
| Census files and API (all) | Pass: public domain |
| California HCD progress reports | Pass: CC0 |
| Austin permits | Pass: public domain |
| Minneapolis permits | Pass: copyright waived |
| Portland BDS permits | Pass: City of Portland Terms of Use for Open Data, PDDL 1.0 |
| Portland State University populations | Pass: no use ban; report tables CC BY 4.0 |
