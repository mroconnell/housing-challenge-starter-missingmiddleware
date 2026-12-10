# ADU without Wisconsin local permit data: plan (written before any count)

Written 2026-12-10 at Ryan's suggestion: "we probably don't need the WI places in the model. We can just list the existing small number of ADU permits/yr as a sensitivity". This is a model comparison, not a test: Ryan picks. The audit reviewed this plan before any counted run (`audit/adu_no_wi_permit_plan_review_2026-12-10.md`). **No expected result.** No tool change without Ryan's OK.

## What Wisconsin permit data does today

The engine (`missing_middleware/model/engine.py`) computes, for each area `a`, path `p` and year `t`:

- **Current-law baseline:** B = H × x × g ÷ 1,000.
- **Law's addition:** A = H × max(y − x × g, 0) × ramp ÷ 1,000.
- **With-law rate:** y = max(Madison floor, level from the statewide model, x).

Wisconsin permit records enter in three places:

| Role | Input | Today |
| --- | --- | --- |
| 1. Current-law rate x | Own records: Madison, Milwaukee, Pleasant Prairie, Sun Prairie, Fitchburg. Rule-group rates (prohibited 0.023, restricted 0.051, at benchmark 0.188) measured from those records and applied to the 37 coded places and to uncoded places | Baseline 786 permits over Years 1–5, subtracted from the addition |
| 2. Madison floor | 0.2345 per 1,000 single-family homes a year (Madison 2022–2025 ÷ 0.8) | Minimum with-law rate in every area |
| 3. Checks | Holdout coded places; the rules-versus-activity check | Validation only |

Everything else comes from other states and from scripted Census data: the statewide level and its allocation by home value, the ramp, the no-reform trend and the 90% range.

## The change to test

**Version N (no Wisconsin permit data in the model):**
1. Set x = 0 in every area. The engine then gives A = H × y × ramp ÷ 1,000, the ADU permits the law produces, with nothing subtracted.
2. Remove the Madison floor. y = the statewide model's level alone.
3. Keep everything else as adopted: the 8 states (Massachusetts kept, Ryan 2026-12-10), the levels, home-value allocation, top-code, and the A3 range factors (×0.768 and ×1.302 around typical adoption; the audit agrees they carry over).
   - **The ramp** keeps its adopted rule, (ȳ_t − x̄) ÷ (ȳ_5 − x̄), recomputed with x̄ = 0, because the rule uses today's rates.
4. **The sensitivity:** today's current-law baseline, 786 ADU permits statewide over Years 1–5 (from Wisconsin permit data), shown beside the result with version N minus it. Places with their own records are listed under a fixed rule: every one whose 2022–2025 rate is above its version N rate, with both rates shown.

**Reported side by side:**
- typical adoption and the 90% range, today and in version N;
- how much of the change comes from dropping x, and how much from dropping the floor: one-at-a-time runs in both orders, both shown if the order matters;
- the 10 areas whose result moves most.

Units throughout: ADU permits in Wisconsin over Years 1–5 (2027–2031).

## What changes in meaning

- **The headline stops being "extra" ADUs.** Today it is the law's ADUs minus what current law would produce. In version N it is all the ADUs the law produces, while TOD and middle housing report extra homes. If Ryan adopts N, every place that adds or compares reforms must say so, or subtract the sensitivity:
  - `docs/POLICY_SCENARIO_COMPARISON.md` and the README headlines;
  - the Compare screen (`page_intro.compare` in the bundle);
  - the Model & Assumptions Overview reform table;
  - the slide deck's comparison slide.
- **Places already building above the statewide level lose the "never below today" rule.** Madison and any place at benchmark would be forecast at the statewide level even where they build more today. The run reports these places.
- **The hand-coded Wisconsin rules (37 places) would leave the main numbers too.** Their only role in the model is through x. Under N, they and the "rules not known" split by area move to the How sure page as context on today's rules. They would not be used in any number.

## Why consider it

- **Simpler.** No local permit fetches, rule-group rates or floor.
- **Less exposure to the data rules.** The five city fetches are scripted, but the site terms of Pleasant Prairie, Sun Prairie and Fitchburg reserve all rights, and Pleasant Prairie's own site now blocks scripts.
- **Against:** the tool no longer measures against a Wisconsin baseline, and places that already build ADUs are treated like everywhere else.

## Open for the audit

1. Is x = 0 the right reading of Ryan's idea? The alternative keeps a baseline from a non-Wisconsin no-law rate (other states' no-law places). That rate gives about 4,390 ADU permits statewide. That is about 5.6 times today's 786, a comparison that itself rests on Wisconsin permit data, so it is not proposed. *Audit: x = 0 is fair.*
2. Should the floor go too, or stay as a constant labelled "development calibration" (the organisers' option 3)? *Audit: dropping it is a model choice, not a data-rule need. It must not stay as a typed constant: either drop it, or compute it in script. Version N drops it.*
3. Do the A3 range factors carry over unchanged? They measure how far the model missed other states' with-law levels, which version N still uses. *Audit: yes.*

## Outputs

- Code: `scripts/run_adu_no_wi_permits.py`, written after the audit clears this plan; the counted run is logged with its time.
- Results: `docs/adu/NO_WI_PERMIT_DATA_RESULTS.md`.
