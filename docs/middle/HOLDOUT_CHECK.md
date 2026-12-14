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
