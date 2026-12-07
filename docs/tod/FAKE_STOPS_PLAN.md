# TOD fake-law test: fake reform stops (DRAFT plan v1, not locked)

Status: draft for Ryan and the audit, 2026-12-07. No counts have been run. Nothing in the tool changes from this
test without Ryan's OK.

## 1. Question

If no law had passed, how big an "effect" would our method find by chance? Turned into Wisconsin homes permitted over
Years 1-5, this gives a range built the same way as middle housing's: the real result minus the spread of fake
results (middle housing: 10,000 sets of fake law states).

## 2. Why the old TOD placebo can't be used

The 28 October check used 1,586 ordinary rail stations and Census net homes per acre. That is a different unit from
the TOD range (permitted homes per 100 lot acres a year), so it cannot be turned into Wisconsin homes fairly.

## 3. What we already have in the right units: fake years (C-PT, run 2026-11-03)

- Same reform and comparison stops, with a fake reform date inside the before window.
- Fake average 14.5 extra homes per 100 lot acres a year (90% range −3.8 to 38.8), 10 places (Saint Paul cannot be
  split). In Wisconsin homes (× 298.97): 4,338 (−1,147 to 11,603).
- Without Seattle Othello: 1.7.
- This checks trends before the reform, not chance. It is reported again beside the new test, as arithmetic only.

## 4. The new test: fake reform stops

- **Where:** inside each of the 11 places, among the comparison stops only (stops that got no reform). Real reform
  stops are never used, so no real effect can leak in.
- **One fake reform:** pick k comparison stops at random and call them "reform"; the rest stay "comparison".
  Compute the effect exactly as the central line does: change in new homes per 100 lot acres a year, after window
  minus before window, fake reform minus fake comparison, within 1/4 mile. Same windows, same lots, same hand-check
  corrections (permit-year estimate), land counted once.
- **Fake group size:** k = the place's real number of reform stops, capped at half its comparison stops (rounded
  down, at least 1). New York and Philadelphia: per rezoning, then averaged within the city, as the central does.
- **One fake set:** one fake reform in every usable place; the plain average over places (as the central).
- **Draws:** 10,000 fake sets, seed fixed before the run (20261207).
- **Wisconsin homes:** fake average × 298.97 (the central line's factor: 4,874 lot acres × 5 years × statewide
  scale 1.2269 ÷ 100).

## 5. Feasibility (stop counts, 1/4 mile, checked 2026-12-07)

| Place | Real reform stops | Comparison stops | Fake group k | Usable? |
|---|---|---|---|---|
| New York (23 rezonings) | 7 (median) | 322 or more | 7 | Yes |
| Philadelphia (83 rezonings) | 3 (median) | 8 or more | up to 4 | Yes |
| Chicago 2015 | 194 | 74 | 37 | Yes |
| Charlotte | 23 | 18 | 9 | Yes |
| Denver | 5 | 27 | 5 | Yes |
| Portland | 75 | 13 | 6 | Yes |
| Salt Lake City | 16 | 11 | 5 | Yes |
| Seattle Mount Baker | 2 | 10 | 2 | Yes |
| Seattle Othello | 2 | 10 (the same stops) | 2 | Yes |
| Saint Paul | 10 | 4 | 2 | Weak (6 possible splits) |
| Austin | 5 | 1 | none | No |

- **Austin:** one comparison stop, so no fake split. Main: average over the 10 usable places. Check: Austin's slot
  takes the fake effect of a randomly chosen other place in each set (11 slots, as the central).
- **Seattle:** both cases share one set of 10 comparison stops, so their fakes are not independent. Reported as is.

## 6. What we report

| Item | Unit |
|---|---|
| Fake average: median, 5th and 95th percentiles | extra homes per 100 lot acres a year |
| Same, in Wisconsin homes | extra homes permitted, Years 1-5 |
| **Range, middle-housing style:** 10,028 minus the fake 95th percentile, to 10,028 minus the fake 5th | extra homes permitted, Years 1-5 |
| Rank: share of fake sets at or above the real average (33.5) | share of 10,000 |
| Per place: fake median and 5th to 95th | extra homes per 100 lot acres a year |
| Beside it: the fake-years result (section 3) and the tool's range, 3,922 to 16,335 | extra homes permitted, Years 1-5 |

## 7. Reading rule (fixed now)

- Real average above the fake 95th percentile: the effect stands out from chance.
- Between the 5th and 95th: can't tell it from chance.
- The 5th and 95th cut-offs are a convention, as in middle housing.

## 8. What this test can and can't show

- **Can:** how much the result moves just from which stops happen to get rezoned.
- **Can't:** bias from cities choosing land builders already wanted. Fake stops are picked at random; real reform
  land was not. The fake-years check (section 3) speaks to that a little.
- **Can't:** whether homes moved from elsewhere (see SHIFT_TEST_PLAN.md).
- With 10 places, the fake spread itself is uncertain; this is stated beside the range.

## 9. Order

1. Audit reviews this plan. Fixes go in before any count.
2. Ryan's OK to run.
3. Code, audit code review, then the counted run.
4. Results to Ryan. The tool changes only with his OK.
