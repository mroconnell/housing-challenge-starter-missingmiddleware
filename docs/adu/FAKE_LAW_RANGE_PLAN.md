# ADU fake-set range (level spread): plan, with a feasibility finding (no count run)

Written 2026-12-07 at Ryan's request, relayed by the coordinator: test an ADU range built from fake law states, as the middle housing range is. No count has been run. **No expected result.** No tool change without Ryan's OK.

## Why a new test

- **The 27 October placebo** (PLACEBO_PLAN.md) used only two law places, California and Washington outside Seattle. Converted to Wisconsin it gives roughly −1,970 to +8,500 extra ADU permits. That isn't a fair comparison with today's 8,055 to 13,666.
- **Middle housing builds its range differently.** It takes the real four-state result and adds the 5th–95th percentile spread of 10,000 sets of fake law states of the same size, each spread taken around the fake median.
- **This plan does the same for all 8 ADU law states.**

## The main obstacle, stated first

- **No ADU counts in no-law states.** Middle housing can draw fake law states from 34 comparison states, because the Census counts 2–4 unit permits everywhere. Nothing similar exists for ADUs:
  - the Census permit survey has no ADU flag;
  - only about 40% of California's ADUs show up in it at all (DATA_RULES_CHECK.md).
- **So the fake units must come from ADU series in places and years with no new state ADU law.** The pool, built from data already in the repository:

| Pool member | ADU series | Years used as "no new law" | Notes |
| --- | --- | --- | --- |
| Washington counties (OFM cities summed by county) | OFM ADU column, all 289 cities | 2011–2022 | State rules constant since 1993; parking rule 2021 (SB 6617) flagged |
| California counties (cities and county areas summed) | BuildinganADU compilation | 2012–2016 | Before the 2017 law; early zeros are reported values, not proof of none |
| Austin, Denver, Minneapolis, Honolulu, Montgomery County, Bozeman | city and county series | years outside each place's own rule changes (other_cities_reforms.csv) | Local reforms cut out |

- **Minimum pool, fixed now:** at least 24 units, each with at least 2 "before" and 3 "after" years at some fake law year. If fewer qualify, report "not feasible" and stop.

## The statistic (fixed now; the same for real and fake sets)

For a set of 8 law units:
1. **A level per unit.** Each unit's ADU rate in after-years 1–3 (law year dropped), in ADU permits per 1,000 single-family homes per year, homes-weighted over its years.
2. **The set's level.** The equal-weight mean of the 8 units' log rates, the same equal-state weighting as stage 2 today.
3. **The Wisconsin addition.** Every Wisconsin place's with-law level is scaled by exp(set level − the real 8 states' level). The adopted engine is then rerun: same ramp rule, current rates, trend and allocation. The result is extra ADU permits over Years 1–5.

**Fake sets.** Each fake set takes 8 distinct pool units. Each unit gets a fake law year drawn uniformly from the years its window allows. There are 2,000 sets, seed 20261207, and no unit appears twice in a set.

## What gets reported (same units throughout: extra ADU permits in Wisconsin, Years 1–5)

1. **The real value:** today's typical adoption, 10,492, recomputed by this statistic as a check.
2. **The fake range on its own:** the 5th–95th percentile of the 2,000 fake additions, and the fake median.
3. **The middle-housing-style range:** real + (fake 5th − fake median) to real + (fake 95th − fake median).
4. **Today's range beside it:** 8,055 to 13,666.

**How to read it:**
- The fake median is what the method gives in places with no new law. It is not expected to be zero, because pool places were already building ADUs.
- The gap between the real value and the fake median is the part the fake test attributes to the laws.

## Limits stated in advance

- **The pool is mostly Washington and California counties.** Both had older state ADU rules in force, so the units are "no new law", not "no law". Their levels may sit above typical no-law places.
- **Units differ from real law states.** Counties and cities are smaller than states, so the fake spread may be wider than a state-level spread.
- **California's 2012–2016 counts** are thin and partly unreported.
- **This is a range check, not a causal estimate.** The fake units' "after" years still carry their own trends.

## Open for the audit

1. Is the pool, with older state rules in force, acceptable as "no new law"? Or should Washington and California be dropped, which likely leaves too few units?
2. Is the statistic right? It is a level transfer, which matches today's model, rather than a before/after change, which most real law states can't provide because they have no years before their law.
3. Should the minimum pool size of 24 be higher?

## Outputs

- Code: `scripts/run_adu_fake_law_range.py`, written after the audit clears this plan.
- Results: `docs/adu/FAKE_LAW_RANGE_RESULTS.md`.

## Changes after the audit's review (2026-12-07, `audit/adu_fake_law_range_plan_review_2026-12-07.md`), before any count

The audit's six fixes are taken:
1. **Name.** Middle housing's fakes measure change against comparison places. This design uses a level with no comparison side. So its fake median is the pool's own level, and its spread is a spread of levels. It is renamed "fake-set range (level spread)", not a fake-law test. The line reading the gap between real and fake median as "the part attributed to the laws" is dropped. Older state rules are acceptable as "no new law" for the spread only, labelled, not for the median.
2. **Cap.** The main design takes at most 2 units per state per set (a convention). The uncapped version and the counts by state are reported beside it.
3. **Zero rates.** A unit needs at least 30 ADU permits over its window (a convention, fixed now). Smaller units are left out; there is no ad hoc floor.
4. **Era.** Run both: with a common trend removed first, and with each unit's latest window.
5. **Washington window.** Washington's window ends in 2020, because SB 6617 bound in 2021.
6. **Arithmetic.** If one engine run matches the scale-only arithmetic, the arithmetic is used with 10,000 sets. The real check must give 10,492.

The minimum stays at 24 units (convention), now also with at least 4 states after the cap. The California 2012–2016 compilation is labelled decision D4.

## Feasibility, checked before any count: not feasible on data in hand

The pool was counted from availability only (each unit's years and total ADU permits); no fake set was built.

| Pool member | Qualifying units | Why others drop |
| --- | ---: | --- |
| Washington counties, 2011–2020 | 14 with at least 30 ADU permits (10 with no zero year). King County includes Seattle, whose 2019 change would have to be cut out | 25 counties have fewer than 30 |
| California counties, 2012–2016 | 0 | 5 years can't give 2 before, the law year and 3 after |
| Austin (2016–2023), Denver (2016–2022), Honolulu (2016–2024), Montgomery County (2020–2025) | 4 | Minneapolis, Bozeman and Portland have no window long enough between their own rule changes |
| **Total** | **18 units in 5 states** | |

- **Below the minimum:** 18 is less than the minimum of 24.
- **The cap makes a full set impossible.** At most 2 units per state allows only 6 units per set: 2 Washington counties plus the 4 cities, fewer than 8. So the main design can't be run.
- **The uncapped version would be mostly Washington counties.** Its spread would mostly show how Washington's counties differ, not how states differ.

**Recommendation:** report "not feasible" for the fake-set range and keep today's range, which comes from how far the model missed 7 real states it had not seen. The uncapped run would be labelled descriptive only and run only if Ryan or the audit asks.


## Audit addendum (2026-12-07)

- **Not feasible, confirmed.** The rule was fixed before any count.
- **The uncapped run is not recommended:** about 14 of the 18 units are Washington counties. If it is ever run, it is labelled descriptive and post hoc, never a range.
- **The 30-permit unit rule selects on the outcome.** That is fine for this feasibility check, but a real run would need it labelled.
- **Proposed How-sure line (needs Ryan's OK):** "A fake-set range like middle housing's was planned. Too few ADU series exist for places with no new law (18 units in 5 states; the rule needed 24), so it was not run."
