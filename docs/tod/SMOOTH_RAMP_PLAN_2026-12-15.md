# TOD smoothed timing ramp: locked plan (2026-12-15)

Owner approval: Ryan, 2026-12-15 01:14 UTC ("yeah run that").
Branch `tod-smooth-ramp`, stacked on `tod-rail-main-line` (PR 51).

**Label: chosen after the measured ramp was seen; the win depends on 3 of 10 places.**
The 11 places' yearly effects (and so the measured shares) were already
published in `reference/tod_first_year_check.csv` before this plan.
This note is committed and pushed before any candidate's score is computed.

## Why

- The lines' timing now uses the 11 places' measured yearly shares.
- Those shares jump: about 15%, −3%, 51%, 25%, 11% (years 1–5).
- Each year's 90% range is wide (`tod_first_year_check.csv`, "by year").
- A smoother curve may predict an unseen place's timing better.

## The data

- Input: `reference/tod_first_year_check.csv`, section "per place".
- Columns `year1` … `year5`: each place's yearly effect.
- Unit: extra new homes per 100 lot acres a year, within 1/4 mile.
- 11 rows. Seattle Mount Baker and Seattle Othello are one place.
- Seattle's yearly effects = the plain mean of its two rows.
- So the test has **10 places**, as in the hold-out run
  (`METHOD_DETAILS_2026-12-14.md` section 5).
- Each place's five-year sum S = year1 + … + year5 (may be negative: Portland 2020).

## The candidates (fixed now)

Each gives five yearly shares p1 … p5 that sum to 1.

| Candidate | Shape | Free parameters | Shares |
|---|---|---|---|
| (a) | Even | 0 | 20% each year |
| (b) | Straight-line rise | 0 | proportional to 1, 2, 3, 4, 5 (6.7%, 13.3%, 20%, 26.7%, 33.3%) |
| (c) | Logistic (S-curve) | 2: m, s | fitted to the training places (below) |
| (d) | Measured shares (benchmark, current state) | 4 | mean yearly effect over the training places ÷ its five-year sum |

**(c) exact form.**
- L(t) = 1 / (1 + exp(−(t − m) / s)), t in years since reform.
- Year k covers t from k − 1 to k.
- p_k = [L(k) − L(k − 1)] / [L(5) − L(0)], k = 1 … 5.
- m = midpoint year; s = spread in years.
- All shares are positive; they sum to 1.
- Fit: grid search, m from 0.00 to 8.00 (step 0.01),
  s from 0.05 to 4.00 (step 0.01).
- Fit loss: the same squared error as the test (below), summed over training places.
- Ties in the fit: smallest m, then smallest s.

**(d) on the training places.**
- Place-equal mean of each year's effect over the 10 − 1 = 9 training places
  (Seattle as one place), divided by the sum of those 5 means.
- If that sum is not positive, (d) fails for that hold-out: scored as missing,
  and (d) cannot win.

## The test

- Leave one place out, for each of the 10 places in turn.
- Fit or compute each candidate on the other 9 places.
- Predict the held-out place's yearly effects:
  predicted year k = p_k × that place's own five-year sum S.
- Error: (predicted − measured)², per place and year.
- Score: mean squared error over all 10 places × 5 years = 50 cells.
- Score unit: (extra homes per 100 lot acres a year)².
- Also reported, not used to pick: root mean squared error, and each place's error.

**Pick rule.**
- The lowest score (absolute MSE) wins.
- Ties: any candidate within 5% of the lowest score counts as tied.
- The 5% band is a convention, not a statistical test.
- It is 5% of the MSE (squared units): about 2.5% in RMSE.
- Among tied candidates, the simplest wins.
- Simplicity order: (a) even < (b) straight line < (c) logistic < (d) measured.

**Report-only checks (do not change the pick).**
Seattle and Denver dominate the absolute MSE, so two checks are reported:
- **Drop one place.** Remove each of the 10 places in turn from the whole set.
  Rerun the full leave-one-out test on the other 9. Report whether the winner changes.
- **Share-scale score.** Each place's yearly errors divided by |S|
  (the size of its own five-year sum), then squared and averaged over 10 × 5.
  So every place counts on the scale of its own shares. Report its winner.

Audit fixes added 2026-12-15, before any score (audit of e5af2679).

## Applying the winner

- (a) or (b): their fixed shares.
- (c): refit m and s on all 10 places, with the same grid and loss.
- (d): no change. The tool keeps its current 11-row place-equal shares
  (Seattle's two stations counted as two rows), even though the test used
  the 10-place version (Seattle as one). Stated now, before scoring.
- The winner replaces `timing_11` in `scripts/run_tod_model.py`
  (`eleven_place_build_up()`), so it applies wherever `timing_11` is used now.
- New script: `scripts/run_tod_smooth_ramp_check.py`.
  It writes `reference/tod_smooth_ramp_check.csv` (scores, per-place errors, the winner's shares).

## What changes (timing only)

Only the yearly shares used to split five-year totals into years:

- The yearly bands of every line that uses `timing_11`:
  central (typical), upper (strong), lower (little), and the what-ifs that share it
  (district 10% and 25%, former lower, 2×2 rows, Stacy, Los Angeles, line-age matched).
- The How sure rows by year (`add_2027` … `add_2031` in the sensitivities).
- The chart's yearly path on the TOD screens and in the combined bundle.
- The per-year split of the 90% range (`range90.years`): each end × the central's shares.
- The leave-one-out range ends by year (typical/strong/little low and high).
- The record-year check at the range's high end (`record_check_high`): its peak year and peak
  per 1,000 follow the yearly split.
- Text that names the timing: the "Year 2 dips slightly below zero" sentence
  (`ui/src/scenarios/tod/screens.ts`), the comments and docstrings that say year 2 is negative,
  and the pinned yearly values in tests.

## What does not change

- Every five-year total, central, range and line, statewide and by place and metro.
- The 90% range ends (five-year), the leave-one-out range ends (five-year).
- The baseline and its range.
- The lines that keep their own timing: Auckland, and the New York ramp what-ifs
  (`ramp_new_york`, `ramp_year5_alt`).

## Checks after applying

- Rebuild the TOD bundle, then the combined bundle.
- Every five-year number byte-identical to before; only yearly splits move.
- Python tests, the type check, the build in `ui/`, Playwright.
