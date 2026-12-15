# Vermont out of the ADU model (2026-12-10)

**Owner rule (Ryan, 2026-12-10):** "if there is a state wide law and we have a dashboard with permit data then we should check the licensing and if the licensing allows we can use it." Earlier the same day: "we do not do one county studies."

**This change is post hoc.** It was made after the results with and without Vermont had been seen (`scripts/run_adu_drop_states.py`, `reference/adu_drop_states.csv`).

## How each test state fares under the rule

| State | Source | Share of the state's single-family homes covered | Licence | Result |
| --- | --- | ---: | --- | --- |
| Washington | State OFM permit workbook, every city except Seattle | 52% | Passes | In |
| Oregon | State DLCD reports, 32 cities over 10,000 except Portland | 31% | Passes (ORS 276A.368) | In |
| Rhode Island | State ADU reports, reporting towns | 81–87% | Passes | In |
| Massachusetts | State EOHLC tracker, reporting towns | 81% | Owner decision to rehost | In |
| Maine | State MOCA 2025 survey, reporting towns | 73% of people | Owner decision to rehost | In |
| Utah | State Moderate Income Housing reports, filing places | 80% | Owner decision to rehost | In |
| Vermont | Chittenden County regional inventory only; the state dashboard has no ADU category | 17% | No licence on either | **Out** |

Coverage is already allowed for. Washington and Oregon divide permits by the homes in the covered places only. The others divide by the share of homes (or, for Maine, people) in the towns that reported.

City series (Seattle, Portland, Austin, Denver, Minneapolis) stay as training data only. They are never test states. This is Claude's proposal and is pending Ryan's ruling.

## Old and new numbers

Units: extra ADU permits in Wisconsin, Years 1–5, unless marked.

| Item | With Vermont (before) | Without Vermont (now) |
| --- | ---: | ---: |
| Test states | 7 | 6 |
| 90% range (t × RMS) | 8,055 to 13,666 | **7,882 to 14,721** |
| t multiplier (degrees of freedom) | 1.943 (6) | 2.015 (5) |
| RMS log miss | 0.136 | 0.155 |
| Typical adoption (the former central) | 10,492 | **10,772** |
| Like OR & RI (former lower) | 6,321 | 6,337 |
| Lower factor (RI and OR levels ÷ common level) | 0.6296 | 0.6158 |
| Like CA | 19,790 | 21,542 |
| Former upper (90th-percentile state) | 19,784 | 21,540 |
| Median path of the statewide-law states | 10,038 (8 states) | 8,767 (7 states) |
| Bias-corrected range | 7,517 to 13,318 | 7,218 to 14,073 |
| Current-law baseline | 786 | 786 (unchanged) |
| Range check | 7 of 7 inside | 6 of 6 inside |

**Central by year (permits):**

| Year | 1 | 2 | 3 | 4 | 5 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Before | 1,602 | 1,972 | 2,318 | 2,306 | 2,294 |
| Now | 1,645 | 2,161 | 2,271 | 2,354 | 2,341 |

The ramp is faster in Year 2. The early ramp leaned on Vermont's years 1–4.

**Each state's held-out miss** (log of predicted ÷ observed; positive means the model predicted too high):

| State | Before | Now |
| --- | ---: | ---: |
| Washington | 0.187 | 0.222 |
| Oregon | 0.119 | 0.218 |
| Rhode Island | −0.088 | −0.061 |
| Massachusetts | 0.143 | 0.174 |
| Maine | −0.129 | −0.103 |
| Utah | −0.073 | −0.051 |
| Vermont | 0.174 | out |

**Median path side line.** That line needs at least 4 states in a year. Without Vermont, only Year 1 has 4, so Years 2–5 carry Year 1's median forward. That is why it falls to 8,767.

## What changed in code

- `pooled_regression.STATEWIDE_STATES` and `STATE_CODING` no longer include Vermont. The Vermont series stays documented in `statewide_states.py`.
- `run_adu_causal_a3.py` now takes t from the number of test states; it was fixed at 6 degrees of freedom.
- The two Vermont sensitivities are gone, because the adopted model is now the "Vermont dropped" case. Its totals were 6,336.9 / 10,771.7 / 21,540.1, the same as now.
- The stored lower factor and ramps in `reference/adu_model_params.json` were refreshed from the refit.
- Regenerated:
  - the pooled revision outputs;
  - the engine outputs, sensitivities, reference lines, like-California, market drift, unknown-rules variants, districts, net statewide, placebo and Gate 5 checks;
  - the UI bundle.
