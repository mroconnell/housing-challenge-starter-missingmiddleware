# ADU rerun: 7 law states only, no Wisconsin permits, no Wisconsin rules (results)

Run 2026-12-14 under [SEVEN_STATES_RERUN_PLAN.md](SEVEN_STATES_RERUN_PLAN.md) (locked at commit 6ee465e1 before
running). Outputs: `reference/adu_seven_states.csv`, `reference/adu_seven_states_by_state.csv`. Audit: CLEAR on 6ee465e1, with the additions below. Nothing in the tool has changed.

Units: ADU permits in Wisconsin over Years 1–5 (2027–2031). Ranges: typical × exp(± t(5 df) × RMS log miss of the
6 hidden states).

| Case | Typical | 90% range | Hold-out RMS log miss | Inside (of 6; small sample) |
| --- | ---: | --- | ---: | ---: |
| Adopted (cities in the fit; extra ADUs over today) | 10,758 | 7,885 to 14,679 | 0.154 | 6 |
| Step 2 only: version N on the adopted fit | 11,536 | 8,455 to 15,740 | 0.154 | 6 |
| Step 1 only: cities dropped, Wisconsin side as adopted | 12,315 | 7,780 to 19,493 | 0.228 | 5 |
| **Main: 7 states only + version N (all ADUs the law produces)** | **13,076** | **8,261 to 20,698** | **0.228** | **5** |
| Sensitivity: main with no vacant-lot share | 13,601 | 8,674 to 21,328 | 0.223 | 5 |
| Sensitivity: main minus today's ADUs (adopted current-law baseline, 793; uses the Wisconsin permit data and coded rules removed from the main) | 12,283 | 7,760 to 19,443 | 0.228 | n/a |

- **Dropping the 5 cities raises the typical figure by 1,557 (+14%) and worsens the hold-out test.** The typical
  miss rises from about 15% to about 23%, and Oregon falls outside the range built from the other 5 states (predicted
  1.37, observed 0.90 ADU permits per 1,000 single-family homes a year; log miss +0.42). Five of six misses are
  over-predictions.
- **Version N adds about 760 to 780** on either fit: today's ADUs are no longer subtracted.
- **Overlap with the all-housing baseline:** roughly 0.42 × 793 ≈ 330 of today's ADUs are already in the Census
  permit counts the baseline uses (assumption from California 2018–2025, not reviewed).

## Each hidden state (main fit)

| State | Observed | Predicted | Log miss | Wisconsin if missed like this | Range from the other 5 | Inside |
| --- | ---: | ---: | ---: | ---: | --- | --- |
| Washington | 0.77 | 1.00 | +0.265 | 10,033 | 8,185 to 20,891 | Yes |
| Oregon | 0.90 | 1.37 | +0.419 | 8,597 | 9,203 to 18,580 | No |
| Rhode Island | 1.13 | 1.09 | -0.028 | 13,452 | 7,685 to 22,250 | Yes |
| Massachusetts | 0.92 | 1.17 | +0.235 | 10,341 | 8,068 to 21,194 | Yes |
| Maine | 1.24 | 1.17 | -0.057 | 13,837 | 7,700 to 22,205 | Yes |
| Utah | 1.29 | 1.39 | +0.081 | 12,061 | 7,722 to 22,141 | Yes |

Rates are ADU permits per 1,000 single-family homes a year.

## Post hoc: Seattle only dropped (run after seeing the results above)

Not in the locked plan. Keeps the 4 cities with open-licence permit data (Portland, Austin, Denver, Minneapolis) and
drops Seattle (its OPCD report states no terms). Same code with `CITIES = ("seattle",)`.

| Case | Typical | 90% range | Hold-out RMS log miss | Inside (of 6) |
| --- | ---: | --- | ---: | ---: |
| Seattle dropped, Wisconsin side as adopted | 11,246 | 8,060 to 15,690 | 0.165 | 6 |
| Seattle dropped + version N | 12,018 | 8,614 to 16,767 | 0.165 | 6 |

Log misses: WA +0.221, OR +0.253, RI −0.030, MA +0.199, ME −0.102, UT −0.002.

## Audit additions (2026-12-14)

- **Wisconsin rules are gone from the main.** With every Wisconsin place's benchmark flag, rate bases and today's
  rates blanked, in the engine and in the per-area level inputs, the main central is unchanged: 13,076.08 both ways
  (`scripts/check_adu_seven_states_no_rules.py`). No observed area paths are in use.
- **Hold-out is a small sample.** With 6 states, a correctly sized 90% range catches all 6 only about 53% of the time
  (0.9^6), so "6 of 6" or "5 of 6" says little on its own.
- **Vacant-lot share, Ryan's choice (option 1 only).** The share uses data from 3 of the dropped cities (Portland,
  Denver, Minneapolis). Side by side for option 1: share 0.049 gives 13,076 (8,261 to 20,698); share 0 gives 13,601
  (8,674 to 21,328). Option 2 keeps those cities, so the question doesn't arise there.

## Post hoc checks for the slides (2026-12-14, after the switch to the states-only main)

**California held out (a check, not used by the tool).** California is predicted from the other states and set
against its observed post-law rate. Unit: ADU permits per 1,000 single-family homes per year, 2020–2025.
Run: `uv run python scripts/check_adu_california_holdout.py`; output
`reference/adu_causal_a3_california_holdout_states_only.csv`.

| Fit | Actual | Predicted | Actual ÷ predicted | Log miss |
|---|---|---|---|---|
| Main: 7 states only | 2.88 | 1.05 | 2.74 | −1.01 |
| Sensitivity: 5 city series back in | 2.88 | 0.70 | 4.09 | −1.41 |

Both misses are outside the hold-out range (RMS log miss 0.228, so a 90% range of about ±0.46 in log terms). The
2026-12-02 figure (predicted 1.35, `reference/adu_causal_a3_california_holdout.csv`) came from the older fit, with
Vermont and the cities still in.

**The 98-variable test.** The result kept in the repo is the 2026-12-02 run (`reference/adu_place_variables_*.csv`,
plan `docs/adu/PLACE_VARIABLES_PLAN.md`): no set of the 98 other place variables predicted better than the simple
model. It was run on the fit of that date and has not been rerun on the states-only fit (owner, 2026-12-14: keep that
result for the slides).
