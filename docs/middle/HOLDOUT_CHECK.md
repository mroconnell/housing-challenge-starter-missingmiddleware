# Middle housing hold-out prediction check (post hoc; method locked before the run)

Requested by Ryan, 2026-12-14; design from the audit. **Post hoc:** added after Test 1's results were seen (the
per-state differences are already published in TEST1_RESULTS.md). A check, not a new range: it does not change the
tool's 90% range or any line.

## Method (fixed in this commit, before the script runs)

- **Data:** Test 1's per-state results, M2 (homes in 2–4 unit buildings), reported-only data, main version
  (`reference/middle_test1_states.csv`, `mode = real`, `version = main`). Four states: Oregon, California, Maine, Vermont.
- **Hold-out:** for each state, predict its effect as the plain mean of the other three states' effects (equal
  weights, as Test 1 averages states). Miss = actual − predicted.
- **Units:**
  1. Rate difference, extra 2–4 unit homes per 1,000 single-family homes per year (Test 1's second unit).
  2. Tool units: that rate applied to Wisconsin as the tool does, extra homes in 2–4 unit buildings over Years 1–5
     = rate × 1,839,569 single-family homes ÷ 1,000 × (4 full years + the measured Year 1 share, −0.2136).
  3. Log rate ratio (Test 1's primary unit), as a second view.
- **Summary:** each state's miss, and the root-mean-square (RMS) miss over the four, in each unit.
- **Label:** small sample (4 states; each prediction rests on 3). No reading rule: it reports size of misses only.
- **Script:** `scripts/middle_holdout_check.py`; output `reference/middle_holdout_check.csv`.

## Results (run 2026-12-14, after the method commit ea063576)

Process note (audit): the method was committed first (ea063576); the script landed together with the results
(ad08a47c), not with the method. Both went straight to main; later changes go by pull request.

Small sample: 4 states, each predicted from 3. Tool units = extra homes in 2–4 unit buildings in Wisconsin over Years 1–5.

| Held-out state | Actual (per 1,000 SF homes/yr) | Predicted from other 3 | Miss | Miss, tool units (homes) | Miss, log ratio |
| --- | ---: | ---: | ---: | ---: | ---: |
| Oregon | +0.56 | +0.11 | +0.45 | +3,126 | +0.34 |
| California | +0.05 | +0.29 | −0.24 | −1,657 | −0.36 |
| Maine | +0.12 | +0.26 | −0.13 | −937 | −0.05 |
| Vermont | +0.17 | +0.24 | −0.08 | −532 | +0.08 |
| **RMS miss** | | | **0.27** | **1,849** | **0.25** |

- **Reading (descriptive only):** a single state's effect misses the others' average by about 1,850 extra homes over
  Years 1–5 in Wisconsin terms (RMS). For scale only, the tool's 90% range is 4,997 homes wide (−482 to +4,515); the
  two are not the same kind of number. By construction each miss is 4/3 of that state's gap from the four-state mean,
  so this check restates the spread between states rather than testing a separate prediction.
- **Oregon is the outlier:** it gained far more than the other three predict (+3,126 homes). California gained less.
- In this check, every state's actual and predicted effect is positive.
- Not a new range and no tool change.
