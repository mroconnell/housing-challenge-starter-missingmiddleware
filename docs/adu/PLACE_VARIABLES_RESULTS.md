# ADU "typical place" variables: results

Run 2026-12-02 under [PLACE_VARIABLES_PLAN.md](PLACE_VARIABLES_PLAN.md), written and audited before any count. The code was cleared by the audit after fix commit 8d4812d9. Code: [`scripts/run_adu_place_variables.py`](../../scripts/run_adu_place_variables.py); Wisconsin check: [`scripts/run_adu_place_variables_wi.py`](../../scripts/run_adu_place_variables_wi.py). Outputs: `reference/adu_place_variables_*.csv`. Nothing in the tool has changed. Ryan decides.

**Units.**
- **Place score:** held-out Poisson deviance per California jurisdiction-year (10-fold), lower is better.
- **State score:** root mean square log miss over the 7 hidden non-California states, lower is better; today's is 0.136.
- **Wisconsin figures:** extra ADU permits, 2027–2031.

## Answer

- **One within pair passes Ryan's low bar, just barely: homes per square mile + households of 4+ people (l01 + a12), added to today's three.**
  - It was picked in 5 of the 10 California folds.
  - It is not flagged as luck.
  - Its family's honest score beats today's model by 0.2%: 24.04 against 24.08.
- **A second pair also passes:** homes built 1940–1959 + households of 4+ people (h11 + a12), picked in 4 of 10.
- **The most stable result: households of 4+ people (a12) is in every A pick, in all 10 folds.**
- **The size of the gain is small.**
  - Chosen and scored on the same folds, both pairs sort places about 13% better (place score 20.8 against 24.0, all folds pooled). That figure is optimistic.
  - Picked honestly, fold by fold, the gain shrinks to 0.2% (24.04 against 24.08, the mean of the 10 fold scores; today's pooled score is 23.97). A beat today in 6 of 10 folds. One fold, where a12 + a18 was picked, got much worse (42.75 against 28.77) and wipes out most of the gain.
  - They also predict hidden states slightly worse: 0.145 and 0.140 against 0.136.
- **From scratch (family B), today's three win.** Value, income and size were picked in 9 of 10 folds, and the family's honest score is worse than today's (25.68 against 24.08).
- **Between-state terms fail.** The honest score is 0.191 against today's 0.136, and no state picked the same term more than twice.
  - Alone, owner costs with no mortgage (a18) scores 0.120 and is not flagged as luck.
  - It was picked by only 2 of 7 states, so it fails the bar.
- **What a winner would do in Wisconsin.** Typical adoption moves from 10,492 to:
  - 10,946 with l01 + a12 (+454; range 8,404 to 14,258 if the same range factors are kept);
  - 10,585 with h11 + a12 (+93).
  - **Where homes land can't change.** The tool spreads the statewide total across places by home value alone, so no within winner can change where ADUs land. It can only change the total. Every place moves by the same share: +4.3% and +0.9%.
- **My reading:** keep today's three.
  - The pair clears the low bar, but its honest gain is 0.2%, inside fold-to-fold noise.
  - It makes the hidden-state test a little worse.
  - It shows a sensible pattern: places with more large households and denser places build more ADUs. Worth a sentence on the Why tab, not a model change. This is Ryan's call.

## Families

| Family | Honest score | Today's model | Most picked | Folds |
| --- | ---: | ---: | --- | ---: |
| A: today's three + 1–2 new (within) | 24.04 | 24.08 | l01 + a12 | 5 of 10 |
| B: from scratch (within) | 25.68 | 24.08 | today's three | 9 of 10 |
| Between (state means) | 0.191 | 0.136 | h14 (vacancy) | 2 of 7 |

- No candidate was skipped for collinearity: 488 within candidates were all live.
- There were three families, so three chances to win.

## Luck check (shuffle, 200 draws)

| Candidate | Real score | Shuffled 10th percentile | Flagged as luck |
| --- | ---: | ---: | --- |
| A: l01 + a12 | 20.83 | 23.50 | No |
| A: h11 + a12 | 20.71 | 23.43 | No |
| Between: a18 | 0.120 | 0.151 | No |
| Between: h14 | 0.166 | 0.149 | Yes |

## Reference rows: the 7 October sets on today's data

| Within-state set | State score | Place score |
| --- | ---: | ---: |
| none | 0.232 | 54.5 |
| value | 0.208 | 45.4 |
| value + size | 0.178 | 44.1 |
| value + hinge + size | 0.184 | 42.8 |
| **value + income + size (today)** | **0.136** | **24.0** |
| + renter share | 0.174 | 25.1 |
| + pre-law activity (reference only) | 0.183 | 21.8 |

Today's set is still the best of the October sets on the state score.

## Audit

Accepted 2026-12-02 (`audit/adu_place_variables_plan_review_2026-12-02.md`); recomputed numbers match; wording fixes applied.

## Limits

- The within families learn from California's places only. A within winner means "sorts California's places better".
- Seven test states for the state score.
- ADUs built in 2017–2024 can move some 2020–2024 stock variables.
- **c14 (value ÷ rent) and the state score.** c14 gave the best plain state scores (0.106 with h12; 0.113 alone). Those are the best of 488 on a score that was not used for picking, so they are optimistic. It was never picked by the place screen. It is reported, not counted.
- **The Wisconsin check script was not code-reviewed.** It fills Wisconsin's missing variable values with the Wisconsin mean, not county then state.
