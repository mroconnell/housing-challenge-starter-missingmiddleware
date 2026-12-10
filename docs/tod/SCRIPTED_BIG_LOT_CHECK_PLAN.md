# Scripted big-lot check for TOD: plan v1 (2026-12-10, for audit review; not run)

## Why

- **Ryan (2026-12-10):** "we need it all to be scripted".
- **The contest organizers' answer (2026-12-10):** no undocumented manual steps.
- **The check today has two parts:**
  - Every lot with 100 or more new homes is checked for wrong counts and duplicates.
  - In New York and Philadelphia, written rules do this, and a script applies them (`scripts/build_tod_hand_check_rules.py`).
  - In the other places, AI helpers did it in November 2026. They looked up each lot in property records, permit details and web pages. That step is not scripted, and a rerun could give different labels.
- **This plan:** replace the AI-helper part with scripted rules. The AI-helper labels become a development check only, never a model input.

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
- **`reference/tod_scripted_check_vs_ai.csv`:** a development check, comparing the rule result with the AI-helper label on each place's 100+ lots, aggregated by place:
  - agreement on change versus no change;
  - lots where the AI helpers found an error the rules miss, by error kind;
  - lots the rules change that the AI helpers called confirmed.
- **The committed lot-level file goes:** `reference/tod_hand_check_corrections.csv` and `tod_hand_check_evidence.csv` are removed from the repository. The model reads the rule result at build time. The New York and Philadelphia rule rows are rebuilt by their script at build time too.

## Pass checks (set before the run)

1. **Recall:** the rules catch at least 80% of the 34 AI-helper corrections in the 11 places, counted in homes removed.
2. **False changes:** the rules change at most 5% of the lots the AI helpers called "confirmed".
3. **Reproducible:** two runs give identical output.

**If check 1 fails:**
- I report which kinds are missed, and Ryan chooses one of two options:
  - add a rule (a new plan version, audited again);
  - accept the lower recall.
- The AI-helper labels never fill the gap.

## Then

- **Rerun the TOD model chain** on the scripted check: the 11-place effect, the fake-stops range and the side lines. Report the new central line and range beside today's 10,028 and 4,184–16,288 (extra homes near stops, Wisconsin, Years 1–5).
- **No tool change before Ryan's OK.**
- **Model and Assumptions:** describe the scripted check, and the AI-helper labels as a development check.

## Open question for the audit

- The 30-random-permit spot checks run when each place was set up (`STATION_AREA_PLAN.md`) were AI-helper lookups too. I believe they only screened data quality before counting and change no number; the audit should confirm, or add them to this plan.
