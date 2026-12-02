# ADU "typical place" variables: test plan (written before any count)

Written 2026-12-02 at Ryan's request (Baseline thread, 20:02 and 20:06 UTC). He approved testing 20 shortlisted Census variables, singly and in pairs, and asked for a low bar. No result below has been computed. The audit reviews this plan before the counted run. No tool change without Ryan's OK.

**No expected result.** A variable might cut the miss, change nothing, or make it worse.

## What the model does today

- **Two stages** (POOLED_MODEL.md; adopted configuration A):
  - **Stage 1, within each state.** The place terms are:
    - its home value relative to its state's typical place (log ratio);
    - its household income relative to its state's typical place (log ratio);
    - its size (log single-family homes);
    - law, local-reform and ramp terms.
  - **Stage 2, between states.** Each state's level at its own typical place is pooled into one common level, with no state-level terms. The spread of the 8 states around it is τ.
- **Origin of the place terms.** The three market terms were carried over from California-only work (CA_REGRESSION, 24 October). Ryan regards them as an arbitrary carry-over.
- **Score today.** When each of the 7 non-California states is hidden and predicted from the rest (California always kept in), the root mean square log miss is 0.136, about 14% (A3).
- **Where a new term can act.**
  - **Within each state (stage 1).** Terms relative to the state's mean mainly move permits between places in a state. They change a hidden state's prediction only a little, through the stage-1 refit and curvature.
  - **Between states (stage 2).** Terms here can move a hidden state's whole level.
  - The plan tests both, labelled separately.

## The 20 variables

ACS 2020–2024 5-year. Definitions and table cells are as in `reference/adu_predictive_variables.csv` (scripts/build_adu_predictive_panel.py):

| # | Id | Variable |
| ---: | --- | --- |
| 1 | a01 | Owner-occupied 1-unit detached share of homes |
| 2 | a05 | Homes with 4+ bedrooms |
| 3 | h16 | Median rooms |
| 4 | h12 | Homes built before 1940 |
| 5 | h11 | Homes built 1940–1959 |
| 6 | l01 | Homes per square mile |
| 7 | c01 | Median gross rent |
| 8 | c14 | Median value ÷ (12 × median rent) |
| 9 | c07 | Renters paying 30%+ of income |
| 10 | h14 | Vacancy rate |
| 11 | a11 | Households with someone 65+ |
| 12 | a10 | One-person households aged 65+ |
| 13 | a12 | Households of 4+ people |
| 14 | p07 | Households with children |
| 15 | p09 | Adults 25+ with a bachelor's degree or more |
| 16 | 1 − c10 | Owner homes with no mortgage |
| 17 | a18 | Median monthly owner costs, no mortgage |
| 18 | p16 | Households earning $100k+ |
| 19 | h03 | Homes in 2–4 unit buildings |
| 20 | m02 | Households with 2+ vehicles |

**The mapping of #16 and #17 (checked).** The shortlist describes #16 as "owner homes with no mortgage" and #17 as "owner homes with a mortgage". Those two are exact complements, so a pair of them is meaningless. #17 is therefore taken as a18 (owner costs with no mortgage), as the shortlist's id says.

**How each enters**, mirroring value and income today:
- **Within (stage 1).** Shares and counts enter as the place's value minus its state's homes-weighted mean. Dollars and density enter as the log ratio to that mean.
- **Between (stage 2).** The state's homes-weighted mean, centred across states.
- **Missing values** take the parent county's value, then the state's (as value and income do), and are flagged.

**Member places.** Each comes from its own ACS geography:
- California: 457 jurisdictions. County unincorporated areas use their county.
- Washington: 280 cities. Oregon: 32 cities.
- Maine, Massachusetts and Rhode Island: towns. Utah: 91 places. Vermont: Chittenden towns.
- The five cities.
- The town (county subdivision) tables for ME, MA, RI, UT and VT are not cached. They are fetched once from the Census Data API, into the git-ignored cache, keyless in every record.

## Score (fixed now)

- **Main score.** Root mean square of the 7 held-out log misses: log(predicted ÷ observed) post-law ADU rate, computed exactly as A3 (`loso_ts`, configuration A, CA always in training).
- **Reference.** The adopted model scores 0.136.
- **Reference rows** (Ryan's "7 old October sets"), rerun on today's fixed data (AQ-067 state):
  - none;
  - value;
  - value + size;
  - value + hinge + size;
  - value + income + size (adopted);
  - + renter share;
  - + pre-law activity.

## Families of candidates

1. **Arm A, added to today's three (within):** each of the 20 alone (20 models) and each pair (190).
2. **Arm B, from scratch (within):** singles and pairs from a pool of 23, the 20 plus value, income and size (23 + 253 = 276). Law, local-reform and ramp terms always stay.
3. **Between, singles only (labelled):** each of the 20 state means as the one stage-2 term, plus value and income (22). Pairs are not tried here: 7 training states cannot carry 3 between-state terms.

## Picking winners without peeking: the nested screen

For each family, separately:

1. **Hide one state (the outer state).** For each of the 7 non-California states s:
   - **Inner score.** Score every candidate on the other 6, hiding each in turn and training on the rest plus California.
   - **Pick.** Choose the candidate with the lowest inner score. Ties go to fewer variables, then to today's model.
   - **Test.** Predict s with the picked candidate.
2. **Honest score.** The root mean square of the 7 outer misses is the family's honest score.
3. **What to report:**
   - each family's honest score against 0.136;
   - which candidate each outer state picked;
   - how many of the 7 picked the same one.

This mirrors Parking Test 54.

## Luck check (shuffle)

- **Which candidates.** Every candidate picked in at least 2 of the 7 outer states.
- **How.** Shuffle the new variable's values across all member places (both variables of a pair, each independently). Then rescore with the plain 7-state hold-out. Do this 200 times, seed 20261202.
- **Flag.** A candidate is flagged "could be luck" if its real score is not below the 10th percentile of its shuffled scores.

## Ryan's low bar (proposed; Ryan confirms)

A candidate is **worth bringing to Ryan** if all three hold:
1. its family's honest score is below 0.136;
2. it is picked in at least 3 of the 7 outer states;
3. it is not flagged by the shuffle check.

This is a low bar on purpose. It does not adopt anything:
- a winner would then be rerun through the Wisconsin engine;
- it would be shown beside today's range for Ryan to decide.

## Limits stated in advance

- **Seven test states.** Scores move a lot with one state.
- **Within terms act mostly inside a state.** Their effect on a hidden state's total is expected to be small, whatever they do to where permits land. A within winner would also need a check of how it moves Wisconsin's places.
- **Between terms on 7 states.** One term per model only.
- **Search size.** About 500 candidates were searched, which is why the nested screen and the shuffle check are used.
- **Data.** The variables are 2020–2024 five-year estimates, while the outcome years run 2016–2026.

## Outputs

- Code: `scripts/run_adu_place_variables.py`.
- Data: `reference/adu_place_variables_*.csv`.
- Results: `docs/adu/PLACE_VARIABLES_RESULTS.md`.

## Changes after writing

None yet.
