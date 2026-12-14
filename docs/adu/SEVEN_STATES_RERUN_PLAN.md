# ADU rerun: the 7 law states only, no Wisconsin permits, no Wisconsin rules (plan, locked before running)

Written 2026-12-14, before any number below was computed. The method was chosen for data-rule exposure and plainness,
not from results. Code: `scripts/run_adu_seven_states.py`. Output: `reference/adu_seven_states.csv` and
`reference/adu_seven_states_by_state.csv`. Nothing in the tool changes until Ryan has seen the results.

## Ryan's decisions (slides thread, 2026-12-14 19:08 UTC)

- "5 cities outside WI remove from the main fit after one rerun"
- "11 WI cities and villages: sensitivity only"
- "Rules of 37 WI places: remove"
- "rerun with the 7 states only, with no WI permits and no WI rules"

## What changes

1. **Fit rows.** The pooled fit drops the 5 city series: Seattle, Portland, Austin, Denver, Minneapolis
   (`pooled_regression.CITY_CODING`). It keeps the 7 law states: California (jurisdiction rows) and the 6 statewide
   series (WA, OR, RI, MA, ME, UT). Everything else in the fit stays as adopted (`run_pooled_revision.build` defaults;
   configuration A, California in the common level; option cap_a2).
2. **Wisconsin side: version N** (method audited 2026-12-10, [NO_WI_PERMIT_DATA_PLAN.md](NO_WI_PERMIT_DATA_PLAN.md)):
   today's rate x = 0 in every place (no Wisconsin permit data); the Madison floor off; the ramp rule
   (ȳ_t − x̄) / (ȳ_5 − x̄) recomputed with x̄ = 0. With no x and no floor, the 37 coded Wisconsin rules no longer
   reach the main numbers. Per-area with-law levels are computed as adopted (as in version N on 2026-12-10).
3. **What the main number counts:** all ADUs the law produces in Wisconsin, Years 1–5, not "extra" over today.

## What stays (default picked; Ryan can reverse)

- **The vacant-lot share (0.049)** stays in the main fit. It is a count correction applied to every non-California
  state series (they include ADUs built with a new house), not a fitting point. It comes from Portland, Denver and
  Minneapolis open data (open licences, fetched by script). Sensitivity: share = 0.
- The Minneapolis duplex share only touches Minneapolis rows, so it drops out with them.

## Range and hold-out test (same rules as the adopted A3 range)

- Refit with each of the 6 statewide states hidden in turn (`pooled_regression.loso_ts`, configuration A);
  log error = log(predicted / observed post-law rate).
- 90% range = typical × exp(± t(0.95, n − 1 df) × RMS log error), n = 6 states, so 5 df.
- Each state's own range is built from the other 5 only (t at 4 df × their RMS); report how many land inside.
- Wisconsin terms: typical × exp(−error) for each state.

## Results to report

| Line | What it is |
| --- | --- |
| Main | 7 states only + version N: typical and 90% range |
| Step 1 only | Cities dropped, Wisconsin side as adopted (shows what the cities did) |
| Step 2 only | Version N on the adopted fit (reproduces 2026-12-10 rerun on today's inputs) |
| Sensitivity: minus today's ADUs | Main typical less the adopted current-law baseline (793 over Years 1–5, from the 11 Wisconsin places and the coded groups), range scaled the same way |
| Sensitivity: no vacant-lot share | Main with the share = 0 |
| Hold-out | RMS log miss, per-state errors, inside count, change from 0.154 |

Also stated: the overlap with the all-housing baseline. About 42% of ADU permits show up in the Census permit
counts the baseline uses (California 2018–2025, [DATA_RULES_CHECK.md](DATA_RULES_CHECK.md) section 2), so roughly
0.42 × 793 ≈ 330 of today's ADUs are already in that baseline. This is an assumption, not reviewed.

## Checks the code must pass

- Option "adopted" reproduces `reference/adu_model_statewide.csv` (central 10,758 ± 0.5) and the A3 hold-out RMS
  (0.154 ± 0.0005).
- No city series remains in the 7-state fit rows.
- Engine invariants pass on every run.
