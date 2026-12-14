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

## Hold-out 90% range (method fixed 2026-12-14 before running; Ryan asked for a range that should hold the right answer 90% of the time)

- **For each held-out state:** prediction = mean of the other three states' rate differences (as above).
- **Range around it:** the spread of single fake law states, one state at a time, run with that state's own windows
  (`reference/middle_test1_fakestates.csv`, `mode = real`, M2, reported only, `windows_of` = the held-out state, about
  33 fake states each). Range = prediction + [fake 5th percentile − fake median, fake 95th percentile − fake median].
  This is the same chance spread the tool's range uses, at the size of one state instead of a set of four.
- **Score:** how many of the 4 real states fall inside their own range (0 to 4). Reported in rate units and tool units
  (extra homes in 2–4 unit buildings, Wisconsin, Years 1–5). Also reported with the log rate ratio.
- **Limits:** 4 states cannot measure 90% coverage; 4 of 4 is expected about 66% of the time even when the range is
  right. The range leaves out the uncertainty in the 3-state prediction itself, so it is if anything too narrow.
- **Script:** `scripts/middle_holdout_check.py` (extended); output `reference/middle_holdout_range.csv`.

### Hold-out 90% range results (run after cf3f748a)

All 4 states fall inside their own range, in both units. Tool units: extra homes in 2–4 unit buildings, Wisconsin, Years 1–5.

| Held-out state | Actual | Predicted | 90% range | Inside? |
| --- | ---: | ---: | --- | --- |
| Oregon | +3,914 | +788 | −8,111 to +5,509 | yes |
| California | +327 | +1,984 | −3,355 to +7,982 | yes |
| Maine | +867 | +1,804 | −1,750 to +4,946 | yes |
| Vermont | +1,171 | +1,703 | −4,179 to +5,466 | yes |

- One state's range is wide (about 6,700 to 13,600 homes): a single state varies far more by chance than the four-state
  average behind the tool's range (4,997 homes wide).
- 4 of 4 inside is what a correct 90% range gives about 66% of the time; four states cannot confirm 90%.

- **Reading (audit, 2026-12-14):** a weak check. Fair: each state's miss is within the chance noise of one state.
  Not fair: the range is shown to be right. The ranges (about 6,700 to 13,600 homes wide) are much wider than the misses
  (532 to 3,126), so landing inside is easy.
