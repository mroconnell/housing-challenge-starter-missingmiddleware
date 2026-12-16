# ADU nested calibration test: locked plan (next step)

Status: **locked plan, not run.** Written 2026-12-16 at the owner's request as a next step. It is not part of the 2026-12-16 contest submission, and it changes nothing in the tool until it is run, audited, and the owner approves a change.

## Why this test

The ADU projected range (90%) is centred on the model's answer. Its width comes from the held-out misses: each of the 6 non-California test states is hidden in turn, the model is refitted on the rest, and the hidden state is predicted.

Those misses can also be used to shift the centre, removing the model's average lean. How sure shows this as a check ("Range corrected for the model's average miss"). The problem is that the same 6 states would both measure the lean and judge the shift, so no state is left to show whether the shift helps.

This test fixes that with nested cross-validation. Each state is judged by a shift that was measured without it.

For scale only: in the adopted held-out test, the mean log miss across the 6 states is +0.146 (the model's guesses were above the real counts on average), from `reference/adu_causal_a3_by_state.csv`.

## Shared rules

- **Model:** the adopted ADU model, unchanged: the 7 statewide-law states, the same inputs (median home value, median household income, number of single-family homes in the place), the same ramp, the same data fetched by script.
- **Test states:** the 6 non-California statewide-law states: Washington, Oregon, Massachusetts, Maine, Rhode Island and Utah. California is in every fit and is never hidden, as in the adopted test.
- **Outcome and units:** each hidden state's ADU permits per 1,000 single-family homes per year over its law years, as in the adopted held-out test. Miss = log(predicted ÷ actual).
- **Lock first:** this plan, the pass rule and the script are fixed before any result is seen. The audit reviews the plan and the script before the counted run.
- **Report everything:** every state's numbers are published, whichever way the result goes.

## The test

For each of the 6 test states in turn (the **outer** state, *s*):

1. **Outer prediction.** Fit the model on every state except *s*. Predict *s*. This is the adopted held-out prediction, log miss *e_s*.
2. **Inner lean.** For each of the other 5 test states *j*: fit the model on every state except *s* and *j*, predict *j*, and record its log miss. The inner lean *b_s* is the mean of these 5 log misses. State *s* plays no part in *b_s*.
3. **Inner width.** The inner spread *r_s* is the root mean square of the 5 inner misses after subtracting *b_s*.
4. **Two predictions for *s*:**
   - uncalibrated: the outer prediction, with range exp(± t × RMS of the 5 inner misses), t at 4 degrees of freedom;
   - calibrated: the outer prediction × exp(−*b_s*), with range exp(± t × *r_s*), t at 4 degrees of freedom.
5. **Score *s*:** the absolute log miss of each prediction, and whether each range holds *s*'s real rate.

Both versions use the same inner fits, so they are compared on equal terms.

## Pass rule (locked)

Calibration **passes** only if all three hold:

1. The calibrated root mean square log miss across the 6 outer states is lower than the uncalibrated one.
2. The calibrated absolute log miss is smaller in at least 5 of the 6 outer states.
3. The calibrated ranges hold at least as many of the 6 outer states as the uncalibrated ranges.

Anything else is a **fail**, and the tool keeps today's range. The same bar applies whichever way the lean points.

## How a pass would feed Wisconsin

Only after a pass, the audit's review of the results, and the owner's approval:

- **Centre:** the adopted typical result × exp(−*b*), where *b* is the mean of the 6 adopted held-out log misses.
- **Range:** that centre × exp(± t × *r*), where *r* is the root mean square of the 6 misses after subtracting *b*, and t is at 5 − 1 = 4 degrees of freedom (one degree is spent on the lean).
- **Shown beside:** the current range stays on How sure as a comparison for one release, labelled as the earlier method.

After a fail, the "Range corrected for the model's average miss" row stays on How sure as a check, and its note says the nested test did not support it.

## Outputs

- `scripts/run_adu_nested_calibration.py` (reuses the adopted fit and held-out code in `scripts/run_adu_causal_a3.py`).
- `reference/adu_nested_calibration_by_state.csv`: for each outer state: the actual rate, both predictions, both log misses, *b_s*, *r_s*, both ranges, and inside or outside.
- `reference/adu_nested_calibration_summary.csv`: both root mean square misses, the count of states where calibration wins, both coverage counts, and pass or fail.
- `docs/adu/NESTED_CALIBRATION_RESULTS.md`: a plain-language write-up.

## Limits

- Only 6 test states. The 5-of-6 rule is a sign test that a pure coin flip would pass about 11% of the time. A pass is evidence, not proof.
- The inner fits use 4 test states plus California. They are weaker than the full fit, so the inner lean and spread are noisier than the adopted ones.
- California's own held-out miss (the model guessed far too low) is not part of this test, because California is never hidden.

## Run order

1. Audit reviews this plan.
2. Write the script; audit reviews the code.
3. Counted run on the owner's Mac.
4. Audit reviews the results.
5. Owner decides whether the tool changes.
