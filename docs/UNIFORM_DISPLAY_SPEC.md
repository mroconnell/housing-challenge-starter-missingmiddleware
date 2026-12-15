# One display for all three reforms: a 90% range, then reasons to believe (draft spec, not shipped)

Drafted 2026-11-03 at the owner's request (18:56: "a range with 90% CI that shows the low and high of that range? Then,
we plot additional lines across them for context as reasons to believe"). Revised 2026-11-04 for the owner's rule (16:49):
"We no longer need 'Center' lines. We're showing a range with a confidence interval. And then we're plotting side lines
against each one". It builds on the tutor's shared rules, the audit, and the parking and ADU threads' inputs.
Revised 2026-12-10 (owner): Vermont out of the ADU model. The ADU range moves from 8,055 to 13,666 to 7,882 to 14,721 ([VERMONT_OUT_RESULTS.md](adu/VERMONT_OUT_RESULTS.md)).
Revised 2026-12-11 (owner): De Pere and Pleasant Prairie out of the Wisconsin ADU rate pools (contest-rules terms check). The ADU range moves from 7,882 to 14,721 to 7,877 to 14,712.
Revised 2026-12-11 (owner rule: every input fetched by script). The ADU range moves from 7,877 to 14,712 to 7,885 to 14,679 ([SCRIPTED_FETCH_RESULTS.md](adu/SCRIPTED_FETCH_RESULTS.md)).
**Nothing in the tool changes until the owner approves this spec.**

All figures are extra homes permitted in Wisconsin, 2027–2031, compared with current law, unless a unit is stated.

## Shared rules

1. **Each reform shows one 90% range, with its low and high ends labelled. There is no centre line.**
2. **One method for the range: fake laws whenever possible (Ryan, 2026-12-08).** The range is the measured result
   placed against many sets of fake reforms (places, states or stops that got no reform, treated as if they had): the
   measured result minus the fake 95th, to minus the fake 5th, percentile. Middle housing, parking and TOD use it.
   Where fake laws can't be run, the reform says why and uses the next best range:
   - ADUs: no fake-law range. There are too few ADU counts in places and years with no new state ADU law
     (`docs/adu/FAKE_LAW_RANGE_PLAN.md`; the audit agreed). It uses the model's held-out prediction error (A3).
   - Otherwise: a place bootstrap of the reform effect (places resampled with replacement).
   Each is 90%, the 5th to 95th percentile.
3. **The current-law range stays separate.** It is shown as its own grey band: for all housing, 53,834 to 208,537 homes over 2027–2031 around a central 118,148 (aims at 90%; shared baseline v6, Census only, 2026-12-14; v5 was 56,993 to 220,774 around 125,081). It held 12 of 12 Wisconsin checks and 88.3% of other-state checks for 2009–2020, a window chosen after the results. It missed the 2005–08 run-up to the crash, like every method tested. Only the statewide total was tested. The two are combined only if a total
   ("current law plus the reform") is shown, and then once, by simulation: a paired draw of each, never a sum of ends.
4. **Two-sided, with no zero floors.** A range may cross 0, and the low end is shown as measured.
5. **Coverage check.** Where a scenario's own test shows its 90% range covers the truth less than 90% of the time,
   the range is widened by the measured factor; otherwise it is shown as is. A range taken from fake-reform estimates
   already carries the true spread and is not widened.
   - Parking: no widening (placebo spread, matched test 40).
   - ADU: factor 1 (6 of 6 states inside; Vermont out per the owner rule, 2026-12-10, [VERMONT_OUT_RESULTS.md](adu/VERMONT_OUT_RESULTS.md)).
   - TOD: no widening since 2026-12-08 (fake-stops range). The coverage test below set the earlier bootstrap range.
   - One method line per reform goes under its range. Reforms are not compared by range width, because the methods
     differ.
6. **Side lines are the reasons to believe.** Each is a thin labelled line across the range: what it is (the method
   and the places), its number and its unit. Several side lines may sit inside one range. None is singled out as
   "the" estimate, and none changes the range.
7. **Exact numbers, one confidence level.** Every range is 90% and quoted at its exact ends, not rounded (owner,
   2026-11-04). **Every number states its unit.** Shares of the 118,148-home all-housing baseline (v6) are given for the low and high
   ends.
8. **Where a doc or table would quote one number, quote the range instead:** "X to Y extra homes, 2027–2031 (90%
   range)".
   - Tables list the reforms in a fixed order (ADUs, Middle housing, TOD, parking), with no ranking. A range midpoint is
     not used as a stand-in for a centre.
   - A total across reforms is a range from a paired simulation of the reforms' draws, never a sum of ends.
   - Side lines may be quoted by name ("the 7-state median path, 8,760"), never as the reform's result.

## The three ranges

| Reform | 90% range | Source of the range | Coverage |
| --- | --- | --- | --- |
| ADUs (ADU permits: second homes on single-family lots, not all homes) | 7,885 to 14,679 (exact; owner 2026-11-04: "Exact numbers everywhere with the same CI"). Label beside it: "Covers law-side error only. It leaves out Wisconsin-side inputs: today's rates where they are assumed (72% of the addition is in such places; the codings tested move the result from 9,592 to 11,085), and how the with-law level is spread across places." | A3 held-out prediction error (model fitted across states; 6 test states, t at 5 degrees of freedom, 2.015) | 6 of 6 states inside; too few to measure a factor, so factor 1 |
| TOD | 3,830 to 16,745 (exact: 3,829.88 to 16,744.59; the real 11-place average 34.2136 minus the fake 95th percentile 21.4047, and minus the fake 5th percentile −21.7881, extra homes per 100 lot acres a year, × 299.01; study-set run of 2026-12-11, set 1). 2026-12-08 to 12-14: 4,184 to 16,288 (central 10,028). Until 2026-12-08: 3,922 to 16,335, the place bootstrap widened ×1.1827 | fake reform stops: 10,000 sets, in each place drawn from stops that got no reform, one shared city draw (`reference/tod_run_2026-12-11_headline.csv`, `docs/tod/STUDY_SET_RUN_2026-12-11.md`, `docs/tod/FAKE_STOPS_PLAN.md`) | not widened (rule 5). 35 of 10,000 fake sets were at or above the real result |
| Parking | −45,853 to +19,818 (exact: the measured average −1.1417 plus the placebo 5th and 95th percentiles minus their median, −3.4364 to +1.4852 permits per 1,000 homes a year, × 2,668,677 eligible homes × 5 ÷ 1,000; `reference/parking_placebo_full_summary.csv`). Shares of the 124,000 baseline: −37.0% to +16.0% | placebo spread around the measured average of the 76 repeal places, unwidened | not widened, and why: test 40's 84% was for a bootstrap range, which parking does not use. This range comes from fake-reform estimates, whose spread already matched test 40 (audit, 2026-11-03), so it is already a 90% range (rule 5). |

## Side lines (reasons to believe)

| Reform | Side lines (label: number) |
| --- | --- |
| ADUs | On the chart: Median path of the 7 statewide-law states: 8,760. Like OR & RI (lowest statewide adoption): 6,330. Like CA (highest statewide adoption): 21,517 (owner, 2026-11-11). On How sure only: typical adoption (the former central), 10,758, around which the range is built; the high end of the spread between the 7 statewide-law states (a 90th-percentile state), 21,516; what-ifs 792 and 2,251; bias-corrected range 7,213 to 14,064. Vermont is out per the owner rule (2026-12-10; [VERMONT_OUT_RESULTS.md](adu/VERMONT_OUT_RESULTS.md)). ADU thread to confirm the first label. |
| TOD | Average district place, 11 places (the former central): 10,230 (10,028 until 2026-12-14). Edge test, rezoned lots' own gain (5 places): 3,958 (from the 2026-12-07 data, before R1 to R4 and the Austin swap). Average scaled to a 15% district (11 places): 12,714. Rezoning near new transit lines, 2×2 (9 places): 13,451. Same minus the growth already under way before the reforms: 5,624. |
| Parking | Measured average, 76 repeal places: −15,234. Median repeal place: −1,557. Oregon state mandate, covered Oregon cities vs Washington cities: about +16,800 (Oregon cities on DLCD's 48-city list in covered metros, against Washington cities at 0.5–2× their population, Portland dropped; Washington's 2024–25 middle-housing parking laws may pull this line toward zero). Not shown: San Diego, Chicago, and the count models that fail the pre-trend check (including the negative binomial, all homes, +204; tests 38–39). On How sure only: the high ends from the improvement rounds, about 27,700 to 49,700. |

- The parking "centre 0" question goes away, and so does its note.
- A side line can sit outside its range (ADU 21,517). It is drawn there and labelled; the range doesn't change.

## Screens affected (all three reforms)

- **Statewide comparison:** one headline card per reform: the 90% range, low and high ends labelled, unit, and shares
  of the baseline for each end. Below it, the side lines, one sentence each. The ADU card says its figures are ADU
  permits (second homes on single-family lots), not all homes.
- **Where the bands come from:** the chart and Where bands are drawn from each reform's draws, so the draws must match
  the card.
  - TOD: its band uses the two ends of the fake-stops range (3,830 to 16,745), spread by the yearly shares.
  - Parking: its draws are the placebo-set averages shifted by (the real average minus the placebo median).
  - ADU: it has no draws, so its band uses the two ends. A total across reforms (paired simulation) needs ADU draws
    first.
- **The yearly chart:** a shaded 90% band (the draws spread along the same yearly ramp), the grey current-law band,
  and the labelled side lines (5-year totals in the legend). No centre line. The "extra homes only" view gets the
  same.
- **Where:** each area shows its range, which scales from the statewide draws because the tool spreads homes by a fixed
  share. Say so in one line. A sortable column uses the range's low end, labelled as such.
- **How sure:** the tornado moves from "difference from the central" to each what-if's own total, drawn against the
  90% range band. The coverage note and method line go at the top.
- **Brief:** the 90% range in the headline sentence, then the side lines.
- **The record-year warning:** checked at the range's high end.
- **Docs owned by the ADU thread** (`README.md`, `docs/POLICY_SCENARIO_COMPARISON.md`, `docs/MODEL_AND_ASSUMPTIONS.md`):
  the Lower / Central / Upper table becomes "90% range" plus "Side lines", in fixed order with no ranking (rule 8).
- **The combined view** stays shelved. If it comes back, it shows a range from a paired simulation of the reforms'
  draws.

## TOD coverage test (proposed, locked before it runs; revised after the audit)

Superseded 2026-12-08: TOD's range now comes from fake reform stops (rule 2), which is not widened. Kept as the record
of the earlier range.

- **Question:** how often does TOD's place-bootstrap 90% range contain the true average effect, given 11 places?
- **Fake effects:** the C-PT fake-years effects (`reference/tod_causal_central_pretrend.csv`), for all 10 places that
  have one. They have the same outcome and unit as the range (extra homes per 100 lot acres a year within ¼ mile). The
  edge-test P1 fake districts are not used, because they measure a different unit (the direct effect at district
  boundaries).
  - Used: New York, Philadelphia, Austin, Charlotte, Chicago 2015, Denver, Portland 2020, Seattle Mount Baker,
    Seattle Othello, Salt Lake City.
  - Left out: Saint Paul. It has no fake-years effect, because its before window is one year.
- **Check 1, width (one check), two pools:**
  - Main pool, which sets the widening factor: the 11 real place effects (the range is built from them). Truth =
    their mean, 33.54.
  - Sensitivity pool: the 10 fake effects. Truth = their mean.
  - For each pool: each run draws 11 places with replacement from the pool and builds the same 2,000-draw bootstrap 90%
    range. Coverage = the share of runs whose range contains the pool's true average. 1,000 runs, seed 20261103.
  - No injected sizes: adding a constant shifts the draws and the truth equally, so it cannot change coverage.
- **Check 2, bias (reported beside):** the fake effects' mean and its 90% range. C-PT found 14.5 (−3.8 to 38.8),
  against the real 35.4, and 1.7 without Seattle Othello (9 places). The range includes 0, so this check neither
  shows nor rules out bias; the text says so. Widening fixes width, not bias.
- **Widening rule, fixed now:** if the main pool's coverage is below 90%, widen both ends away from the bootstrap
  point estimate (used only for this, not shown) by the factor that brings coverage to 90% in this simulation. Show
  the widened range with one line saying so. At 90% or above, show it as is.

### Results (run 2026-11-04, owner approved 16:51)

- **Timing:** the lock was committed 2026-11-03 (e1994c8b), before any run. The script and the results came in one later
  commit (e276824b, 2026-11-04).
- **Factor:** about 1.18 (1.17 to 1.26 depending on the order places are drawn in; 1.1827 with the fixed order).
- **Caution:** a check on the fake effects covered less (69%), so the widened range may still be narrow.


Run as locked: `scripts/run_tod_coverage_test.py`, output `reference/tod_coverage_test.csv`. 1,000 runs per pool, 11
places drawn per run, 2,000-draw bootstrap per run, seed 20261103. Effects are extra homes per 100 lot acres a year
within ¼ mile.

**Check 1, coverage** (share of 1,000 runs whose 90% range holds the pool's true mean):

| Pool | Places in pool | True mean (homes per 100 lot acres a year) | Runs covered (of 1,000) | Coverage (%) |
|---|---|---|---|---|
| Real effects (main) | 11 | 33.54 | 845 | 84.5 |
| C-PT fake effects (sensitivity) | 10 | 14.51 | 686 | 68.6 |

- Both pools fall below 90%.
- The main pool sets the widening.

**Check 2, bias** (homes per 100 lot acres a year):

| Measure | Places | Mean | 90% range |
|---|---|---|---|
| Fake effects | 10 | 14.51 | −3.84 to 38.81 |
| Fake effects without Seattle Othello | 9 | 1.72 | not computed |
| Real effects, for comparison | 11 | 33.54 | 16.27 to 51.37 |

- The fake range includes 0.
- So bias is neither shown nor ruled out.
- Widening fixes width, not bias.

**Widening** (main pool coverage 84.5% is below 90%):

| Item | Value |
|---|---|
| Widening factor f (ratio, both ends) | 1.1827 |
| Coverage with f applied (%) | 90.0 |
| Published 90% range (Wisconsin homes, 2027-2031) | 4,866 to 15,361 |
| Point used for widening only (homes; 33.5373 × 298.97) | 10,028 |
| Widened 90% range (Wisconsin homes, 2027-2031) | 3,922 to 16,335 |

- Show 3,922 to 16,335 as TOD's range.
- One line says it was widened.
- Simulation noise: f moves with place order.
  - Reversed and sorted pool orders gave f = 1.169 and 1.255 (coverage 85.6% and 81.4%). Not part of the lock; the
    locked run (sorted place names, as the export script) stands.

## Open questions for the owner

1. **Approve the spec** for building? The build touches every scenario's screens; I would do the shared parts and
   TOD, and the ADU and parking threads their own numbers and side-line labels.
