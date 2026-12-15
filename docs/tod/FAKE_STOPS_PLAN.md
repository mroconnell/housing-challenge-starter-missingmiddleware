# TOD fake-law test: fake reform stops (plan v2, LOCKED 2026-12-07)

Status: locked on Ryan's "go" (2026-12-07 20:39 UTC). v2 folds in the audit review (`audit/tod_fake_stops_plan_review_2026-12-07.md`, 6 fixes).
No counts have been run. Audit code review (57608be): 4 fixes applied before the counted run (Seattle station
matching, factor 299.00 from the central's file, draw counts, city-wide spillover). Nothing in the tool changes from this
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
  split). In Wisconsin homes (× 299.00): 4,338 (−1,147 to 11,603).
- Without Seattle Othello: 1.7.
- This checks trends before the reform, not chance. It is reported again beside the new test, as arithmetic only.

## 4. The new test: fake reform stops

- **Where:** inside each of the 11 places, among the comparison stops only (stops that got no reform). Real reform
  stops are never used, so no real effect can leak in.
- **One fake reform:** pick k comparison stops at random and call them "reform"; the rest stay "comparison".
  Compute the effect exactly as the central line does: change in new homes per 100 lot acres a year, after window
  minus before window, fake reform minus fake comparison, within 1/4 mile. Same windows, same lots, same hand-check
  corrections (permit-year estimate), land counted once.
- **Fake group size (main):** k = the place's real number of reform stops, capped at half its comparison stops
  (rounded down, at least 1). The half cap is a convention. Real and fake lot acres are reported per place.
- **Check, matched land:** fake stops are added until the fake group holds the real reform group's share of the
  place's 1/4-mile lot acres, capped at half the comparison acres. (In Chicago, Portland, Charlotte and Saint Paul the
  main fake groups are much smaller than the real ones.)
- **New York and Philadelphia:** each rezoning draws from its own comparison stops; fakes are averaged within the
  city, as the central does.
- **One fake set:** one fake reform in every usable place; the plain average over places (as the central).
- **Draws:** 10,000 fake sets, seed fixed before the run (20261207).
- **Wisconsin homes:** fake average × 299.00 (the central line's factor, read from the same file: 4,874.1 lot acres
  × 5 years × statewide scale 1.2269 ÷ 100; 33.5373 × 299.00 rounds to 10,028).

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

- **Austin:** one comparison stop, so no fake split. Main: 11 slots, as the central; in each set Austin's slot is an
  independent draw from another place's fakes (a separate random place and a separate random split). Check: the
  plain average over the 10 usable places.
- **Seattle:** both cases share one set of 10 comparison stops. In each set both fake groups are drawn together
  without overlap (2 + 2 stops); the other 6 are the shared comparison. Check: the two Seattle cases merged into one.
- **Saint Paul:** 4 comparison stops give only 6 possible splits, so its fakes take 6 values, not a smooth spread.
- **Spillover check:** comparison stops within 1/2 mile of any real reform stop in the same place (in New York and
  Philadelphia, any rezoning's) are left out of the fake draws (they may have gained or lost from the real reform next
  door).
- **Seattle stations** are matched across the two cases by station key (stop numbers restart in each case); the run
  checks there are exactly 10.
- **No silent drops:** redraws and failed draws are counted per case and reported. If any fake set has an empty slot,
  the run stops.

## 6. What we report

| Item | Unit |
|---|---|
| First, the smallest effect this test can detect: 2.486 x the SD of the fake averages | extra homes per 100 lot acres a year |
| Fake average: median, 5th and 95th percentiles | extra homes per 100 lot acres a year |
| Same, in Wisconsin homes | extra homes permitted, Years 1-5 |
| **Range, middle-housing style:** 10,028 minus the fake 95th percentile, to 10,028 minus the fake 5th | extra homes permitted, Years 1-5 |
| Point beside it: (33.5 minus the fake median) x 299.00, shown next to 10,028 | extra homes permitted, Years 1-5 |
| Rank: share of fake sets at or above the real average (33.5) | share of 10,000 |
| Per place: fake median and 5th to 95th | extra homes per 100 lot acres a year |
| Beside it: the fake-years result (section 3) and the tool's range, 3,922 to 16,335 | extra homes permitted, Years 1-5 |
| Checks: matched land, 10 places without Austin, Seattle merged, spillover | as above |

- **How it would be shown (if Ryan agrees):** the fake range alone, beside the tool's range on How sure. It is not
  combined with the place bootstrap.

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

## 10. Results (counted run, 2026-12-07, commit 9cae56d, seed 20261207, 10,000 fake sets per version)

Files: `reference/tod_fake_stops.csv`, `reference/tod_fake_stops_by_place.csv`, `reference/tod_fake_stops_draw_counts.csv`.
No set had an empty slot. Redraws were few (most: Portland in the spillover version, 1,261 redraws over 10,000 sets).

| Version | Smallest detectable (per 100 lot acres a year) | Fake median | Fake 5th to 95th | Range, Wisconsin homes Years 1-5 | Point | Fake sets at or above real |
|---|---|---|---|---|---|---|
| Main, 11 slots | 30.4 (0.91 x real 33.5) | 0.3 | −20.9 to 19.5 | 4,184 to 16,288 | 9,948 | 11 of 10,000 |
| Check: 10 places, no Austin (real 34.5) | 32.0 | 0.4 | −21.9 to 20.5 | 4,198 to 16,857 | 10,211 | 7 of 10,000 |
| Check: Seattle merged (real 32.0) | 26.9 | 0.9 | −19.2 to 16.1 | 4,757 to 15,324 | 9,299 | 2 of 10,000 |
| Check: matched land | 31.1 | 0.8 | −21.5 to 19.8 | 4,112 to 16,463 | 9,775 | 7 of 10,000 |
| Check: spillover | 30.2 | 0.0 | −20.8 to 19.1 | 4,303 to 16,246 | 10,039 | 12 of 10,000 |

- **Reading (section 7 rule):** in every version the real average is above the fake 95th percentile: the effect stands
  out from chance.
- **But only just detectable:** the smallest detectable effect is 0.84 to 0.93 times the real effect.
- **Beside it:** tool range 3,922 to 16,335; fake-years check 4,338 (−1,147 to 11,603).
- **Per place:** Denver's fakes are lopsided (median 21.7, 5th to 95th −155.0 to 108.1); the other places' fake medians
  sit near 0. Saint Paul takes only 6 values.
- **Not changed:** nothing in the tool. Showing the fake range on How sure needs Ryan's OK.

## 11. Method fix: shared city draw (coded 2026-12-11; not yet run for counted results)

- **Error (audit):** New York and Philadelphia rezonings drew fake stops independently, then were averaged.
- **Why it matters:** the real city mean averages cases sharing stops and lots. So the fake spread was too narrow.
- **Fix (audit spec), now the default:**
  - Each fake set: one random order of each city's stations, keyed by `stop_key`.
  - Each case takes, in that order, the first k stops of its own pool (after its spillover screen).
  - Matched land: stops added in that same order until the acre share is met.
  - Same city order for every case in a city: New York, Philadelphia, Seattle (Mount Baker, Othello; Roosevelt if
    present), San Francisco (Balboa Park, Glen Park, if present).
  - Seattle under the shared draw: the former no-overlap joint draw from the 10 shared stations is replaced.
  - A failed split redraws the whole city order (at most 200 tries).
  - Austin unchanged. The swap candidate table still has 1 comparison stop within 1/4 mile.
  - Same seed (20261207), same 10,000 sets.
- **Former method kept:** `--independent-draws`, labelled "former method, too narrow for multi-case cities (post hoc
  comparison)".
- **Label:** nested draws make fake reform sets overlap more than real ones (in NY, 57 of 158 real reform stations are
  shared); the shared draw is probably a little wide (conservative), the independent draw a little narrow; the truth
  lies between.
- **Both reported, shared draw primary.** New files from a default run:

| File | What |
|---|---|
| `reference/tod_fake_stops_detect_rank_shared.csv` | Smallest detectable effect and rank, shared draw |
| `reference/tod_fake_stops_detect_rank_independent.csv` | Same, former method (post hoc) |
| `reference/tod_fake_stops_detect_rank_change.csv` | Change, Wisconsin homes near stops, Years 1-5 |

- Tool units: effect per 100 lot acres a year x 4,874.1 / 100 x 5 x 1.2269 (299.00).
- **Before the counted run:** the sanity mean no longer matches. Current data give 34.2765, not 33.5373 (11-place
  plain average, per 100 lot acres a year). The data changed since 2026-12-07; the constants need the audit's OK.
- Test: `tests/test_tod_fake_stops_shared_draw.py` (made-up city, no data).

## 12. Value seen before the counted run (disclosure, 2026-12-11)

- **What was seen.** At about 19:05 UTC the script's sanity check stopped on the updated data and printed the 11-place average: 34.2765 extra homes per 100 lot acres a year. The locked value was 33.5373, so this is +2.2%, roughly 10,249 against 10,028 extra homes. The stop was not a deliberate look.
- **Choices made after it was seen:**
  - Seattle's fake draw now uses each case's full pool in the city order. Before, it was a joint draw over 10 shared stations.
  - Ryan's decision on the shared-station rule for the original places is still pending.
  - Neither may depend on which way the numbers move.
- **When the run reports:**
  - list each change since the lock, with its own effect (R1–R4, the Austin swap, the others);
  - show the old Seattle draw beside the new one once (the new one probably runs a little wide);
  - report the redraw counts.
- **Re-lock:** the constant is re-locked to the counted run's value, in the same commit as the run outputs.
