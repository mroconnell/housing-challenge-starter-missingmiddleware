# Scripted big-lot check for TOD: plan v3 (2026-12-10, for audit review; not run)

**v3 (audit review of v1, 2026-12-10, six fixes):** see "Audit fixes (v3)" at the end; they change R2, R3 and R4, widen the scope to every 100+ lot, fix all thresholds as conventions, and set the outputs.

**v2 (Ryan, 2026-12-10): "Why use AI helper labels at all? Just re-run the TOD numbers in a way that the contest allows - all scripted".** The AI-helper labels are not used at all, not even as a check: no comparison file, no recall test. The rules below are fixed from the kinds of error the data can show, and the run uses only scripted steps.

## Why

- **Ryan (2026-12-10):** "we need it all to be scripted".
- **The contest organizers' answer (2026-12-10):** no undocumented manual steps.
- **The check today has two parts:**
  - Every lot with 100 or more new homes is checked for wrong counts and duplicates.
  - In New York and Philadelphia, written rules do this, and a script applies them (`scripts/build_tod_hand_check_rules.py`).
  - In the other places, AI helpers did it in November 2026. They looked up each lot in property records, permit details and web pages. That step is not scripted, and a rerun could give different labels.
- **This plan:** replace the AI-helper part with scripted rules. The AI-helper labels are dropped (v2).

## What the AI-helper labels changed in the 11 places

The 11 places are those the projected range and the central line are built from.

| Place | Wrong count | Duplicate | Homes taken out (both windows) |
|---|---:|---:|---:|
| Denver 2018 | 13 | 6 | 4,622 |
| Chicago 2015 | 3 | 2 | 1,497 |
| Seattle Mount Baker 2014 | 6 | 0 | 924 |
| Seattle Othello 2012 | 3 | 0 | 523 |
| Charlotte 2019 | 1 | 0 | 103 |
| Austin, Portland, Salt Lake City, Saint Paul | 0 | 0 | 0 |

- **Scale:** 34 lot rows in 5 places. Every other AI-helper label was "confirmed", "plausible" or "unverifiable", and those change nothing.
- **The rule rows are untouched:** New York and Philadelphia are already scripted.
- **Places outside the 11:** LA, San Diego, Honolulu and Bellevue feed only checks. The same rules apply to them, and they are reported the same way.

## The rules (one script, all places; replaces the AI-helper rows)

The 34 rows fall into four kinds of error. Each kind becomes one rule, applied to every lot with 100+ new homes in a window.

| Rule | What it catches | Data it reads | Result |
|---|---|---|---|
| R1 not homes | Hotels, extended-stay hotels, nursing and senior care, student dorms, congregate (sleeping-room) housing | The property file's use or class code for the lot: Denver parcel class, King County complex type, Cook County assessor class, Mecklenburg land use, and the matching fields elsewhere. The code lists are written into the script | The lot's units in that window count 0 |
| R2 same building, two records | A permit and a completion record for one building, not matched, on lots up to 150 m apart | Unit counts (equal within 1%), years (within 2), distance | Keep the earlier record; the other counts 0 |
| R3 re-issued permit | The same unit count (20+) permitted again on the same lot 1 to 4 years later | Permit id, year, units | The later permit counts 0 (as Philadelphia's `phl_reissued`) |
| R4 more units than the building | Several permits on one parcel whose total is over 1.5 times the property file's unit count | The property file's unit or condo-record count | Cap the lot at the property file's count |

- **Fixed in advance:** the code lists and thresholds (1%, 2 years, 150 m, 1 to 4 years, 1.5 times) are set in this plan. The audit may change them before the run, but not after.
- **Missing fields:** where a place has no field a rule needs, that rule is not applied there. The output says so for each place and rule.

## Outputs

- **`reference/tod_scripted_check_summary.csv`:** by place, rule and window, the lots changed and homes removed. No lot rows.
- **The committed lot-level file goes:** `reference/tod_hand_check_corrections.csv` and `tod_hand_check_evidence.csv` are removed from the repository. The model reads the rule result at build time. The New York and Philadelphia rule rows are rebuilt by their script at build time too.

## Pass check (set before the run)

- Two runs give identical output. Every rule reports, by place, whether it could run (the field exists) and how many lots it changed.

## Then

- **Rerun the TOD model chain** on the scripted check: the 11-place effect, the fake-stops range and the side lines. Report the new central line and range beside today's 10,028 and 4,184–16,288 (extra homes near stops, Wisconsin, Years 1–5).
- **No tool change before Ryan's OK.**
- **Model and Assumptions:** describe the scripted check.

## Open question for the audit

- The 30-random-permit spot checks run when each place was set up (`STATION_AREA_PLAN.md`) were AI-helper lookups too. I believe they only screened data quality before counting and change no number; the audit should confirm, or add them to this plan.

## Audit fixes (v3)

These override the sections above where they differ (audit/tod_scripted_big_lot_check_plan_review_2026-12-10.md).

1. **No gate on the AI-helper labels.** They were seen before the rules were written, so they could not test them fairly; v2 already dropped them. The only pass check is two identical runs. The model is also shown with no big-lot check at all (10,717 central, every correction off; measured 2026-12-10), beside the scripted one.
2. **R2 and R3 must not remove real twin buildings in phased projects.**
   - R2 pairs one permit with one completion only (one-to-one, nearest first). A second same-size record on another lot stays.
   - R3 needs the same parcel, not just a nearby point.
   - The output gives homes removed by rule and place.
3. **R4 caps only where the property file postdates the window.** Its vintage must be later than the window's end plus the place's completion lag. Elsewhere R4 does not run, and the output says so.
4. **Scope: every lot with 100+ new homes in a window, in every place and every role.** That covers reform stops, comparison stops and the lots the fake-stops test draws from, so fake and real are cleaned the same way.
5. **Thresholds are conventions, fixed now and not tuned:**
   - lots: 100+ homes in a window;
   - R2: units equal within 1%, years within 2, 150 m;
   - R3: 20+ units, 1 to 4 years later, same parcel;
   - R4: 1.5 times the property-file count.

   R1's code lists are written into the script with a citation to each place's published code dictionary, one line per code. The audit checks the lists in the code review before the counted run.
6. **Outputs, in the tool's units:**
   - the central line and the 90% range, in extra homes near stops, Wisconsin, Years 1–5, beside today's 10,028 and 4,184–16,288 and the no-check version;
   - the fake-stops smallest detectable effect, recomputed (today 0.91 times the real effect).

**Also, from the audit:**
- **The 30-random-permit spot checks at place set-up** (`STATION_AREA_PLAN.md`) changed no number directly. They led to code fixes that are now scripted. Model and Assumptions describes them as a development step.
- **New York and Philadelphia:** their rule inputs (MapPLUTO 18v1, L&I permits) must be fetched by script. The code review confirms this, and adds a fetch step where one is missing.
