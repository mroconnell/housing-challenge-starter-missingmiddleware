# TOD: is the measured gain partly homes moved from elsewhere? (DRAFT plan v2, not locked)

Status: draft for Ryan, 2026-12-04. v2 folds in the audit review
(`audit/tod_shift_and_lot_table_plans_review_2026-12-04.md`). No counts have been run. Nothing in the tool changes
from these tests without Ryan's OK.

## 1. Two questions

Our effect for each place is (change at reform stops) minus (change at comparison stops), within ¼ mile of the
stops, in extra homes per 100 lot acres a year. Most comparison stops are in the same city.

1. **Double count.** If the reform pulled building away from the comparison stops, they dip and the effect is too
   big (Ryan, 2026-12-04). Tests S1 and S2.
2. **Net new homes (Kestelman 2025, Los Angeles TOC).** Even with clean comparison stops, homes at reform stops may
   have been built elsewhere in the city or metro anyway. Then the statewide addition is smaller than the local gain.
   Only a whole-city or whole-metro test can see this. Tests S3 and S4, plus the 1-mile line now.

**Aim: a bound, not a yes or no.** The likely honest result is "the shift is at most X homes". It becomes a
comparison scenario beside the central line.

## 2. What we already know (3 November 2026)

- The ring just outside the rezoned land did not lose building in any place.
- Counting every lot within 1 mile keeps the pooled gain positive: 9.6 extra homes per 1,000 city homes over 5 years
  (90% range 1.5 to 22.1). 6 of 11 places lose part of the ¼-mile gain farther out.
- Whole-city permits against similar cities elsewhere cannot see effects this size.

## 3. Now, no new test: "net within 1 mile" comparison scenario

- Turn the existing 1-mile result into Wisconsin homes, the same way as the central line. Shown as a comparison
  scenario, labelled "net within 1 mile of stops", for Ryan to decide on. Arithmetic only, no new counts.

## 4. Tests

Each test states the smallest shift it can detect before any count (power first). Every reading rule is two-sided:
**shift shown**, **opposite of a shift shown**, or **can't tell**. "Can't tell" is never read as "no shift"; in that
case the upper end of the range is reported as the largest shift the data allow.

Uncertainty for pooled results: resample places, then stops within each place (as the main effect does).

### S1. Comparison stops in other cities

- **What it measures:** (outside-city comparison change) minus (in-city comparison change). The reform stops cancel
  out, so this compares two control groups directly. Positive = in-city comparison stops dipped = double count.
- **Places:** Chicago (already 73 of 74 outside), Seattle Mount Baker and Othello, Portland, Saint Paul, Salt Lake
  City, and Denver if its suburban data pass the terms check. Expected about 5 to 7 places, so the range will be wide.
  Not possible: Austin, Charlotte, New York, Philadelphia.
- **Reform screen:** outside stops must not have had their own station-area upzoning in the window (for example
  Minneapolis for Saint Paul, Aurora for Denver). Checked against the reform lists before counting; screened-out
  stops are listed.
- **Limit stated in advance:** if the reform pulled building from suburban stops too, those dip as well and S1 shows
  nothing. S1 can only see a pull from in-city stops.
- **Reading rule (fixed now):** pooled value with its 90% range above 0: shift shown. Range below 0: opposite shown.
  Range includes 0: can't tell; report the upper end.

### S2. Did the comparison stops dip, against the rest of the metro?

- **One source on both sides:** Census Building Permits Survey. Comparison stops' change is measured with the
  permits of the places they sit in, against the rest of the metro, per 1,000 existing homes a year. Where a place
  holds both reform and comparison stops, S2 cannot split them; those places are reported as "not measurable".
- **Fake-years check:** the same comparison on fake reform years before the real one, to see whether the comparison
  places already drifted from the metro.
- **Reading rule:** same three-way rule as S1.

### S3. Power check (before S4)

- For the city-against-rest-of-metro design (S4) and the old city-against-similar-cities design, per place and
  pooled: the smallest effect each can detect, from fake reform years in places without reforms.
- If the smallest detectable effect is more than twice the measured station-area gains, report "the whole-city data
  can't answer this" and stop. The factor of 2 is a convention, chosen now.
- Fixes from the audit's code review (2026-12-04): Z = 2.486 (the 90% detectable size); placebo cities size-matched
  (1/2 to 2 times the place's homes; all principal cities shown as a check); pooled noise from 10,000 fake sets, one
  placebo per place, no city twice in a set.

### S4. City against the rest of its own metro (closest to the LA paper)

- Each reform city's total new homes permitted per 1,000 existing homes a year, against the other places in the same
  metro, after minus before. Census Building Permits Survey place files. Pooled over 9 places (New York and
  Philadelphia have no single reform date). Rest of metro = permit places only; much building in the Portland, Austin
  and Salt Lake areas is unincorporated, so it is missing there.
- **Reported:** pooled whole-city net, and net ÷ station-area gain, with a 90% range.
- **Reading rule:** net ÷ gain range above 0.5: mostly new homes. Below 0.5: mostly moved. Spanning 0.5: can't tell.
  0.5 is a convention, chosen now.
- **Limit stated in advance:** building pulled from the suburbs into the city counts as a gain here, but is not a new
  home for Wisconsin's total. So S4 gives an upper bound on the net, not the net. No design here can see moves
  between metros.
- Runs only if S3 says it can see effects of this size. A firm answer needs a detectable size of about half the gain
  or less.

## 5. What we would do with the results

- Offer two comparison scenarios for Ryan to decide on: the central line with the measured shift removed, and with
  the largest plausible shift removed (upper end of the range). Both are labelled post hoc.
- In every case, the How sure page says what was tested, what it can and can't see, and the result.

## 6. Data rules

- BPS place files: public domain, fetched by script (`scripts/fetch_middle_inputs.py`).
- Denver suburban parcels (Adams, Arapahoe, Jefferson counties): read each county's terms first. If one charges,
  needs a login or blocks scripts, Denver drops out of S1. No workarounds.
- Portland Metro RLIS taxlots and the Utah UGRC housing unit inventory: record their terms before use (UGRC's
  general licence is CC BY 4.0, read 2026-12-04; the dataset's metadata is to be checked).
- Every file used gets a manifest entry (URL, date, sha256). Only aggregates are committed.

## 7. Order and time

1. "Net within 1 mile" line (an hour).
2. S3 (an hour). Then S4 if S3 passes (a few hours).
3. S2 (a few hours).
4. S1 (a day or more).

The audit thread reviews the code before each counted run.

## 8. Results so far (2026-12-04)

- **Net within 1 mile** (`reference/tod_net_one_mile.csv`): 7,141 extra homes over Years 1-5 (90% range -4,656 to
  19,117), against 10,028 within 1/4 mile. Labels as in `scripts/run_tod_net_one_mile.py`.
- **S3** (`reference/tod_shift_s3_power.csv`): pooled smallest detectable effect 6.1 (city vs rest of metro) and 3.9
  (city vs similar cities) new homes per 1,000 city homes a year, against a pooled gain of 0.97: 6 and 4 times. Rule:
  "the whole-city data can't answer this". S4 not run. Reading: can't tell, not "no shift".
- **S2 power** (`reference/tod_shift_s2_power.csv`): measurable for Chicago only. Smallest detectable dip 11.7 per 1,000
  suburb homes a year; the largest plausible dip (the whole 1/4-mile effect taken out of the comparison stops' 1/4-mile
  land) is 0.65, 18 times smaller. S2 cannot see a double count; not run.

- **S1 Seattle power:** Seattle has 2 comparison stops outside the city. Smallest detectable shift (per 100 lot acres a
  year, 1/4 mile) 122 for Mount Baker (1.6 times its effect) and 153 for Othello (7.1 times). Not run.
- **S1 Salt Lake City** (`reference/tod_shift_s1.csv`, `scripts/run_tod_shift_s1.py`; audit fixes applied before the
  estimate): 9 suburban TRAX stops open since 1999 (Murray North and Central Pointe screened out) against the 11 in-city
  comparison stops, both sides from the county housing unit inventory with no hand-check corrections. Smallest
  detectable shift 46.5 new homes per 100 lot acres a year, 0.97 times the Salt Lake City effect (48.1): S1 can show a
  shift only if almost all of the gain is a double count.
  Result: 9.0 (90% range -22.1 to 39.7), 0.19 times the effect. Reading: **can't tell**. The largest shift the data
  allow is 39.7, 0.83 times the effect. Checks: Midvale stops also out 8.3 (-27.3 to 44.4); all 11 stops 14.8 (-12.8 to
  45.3); in-city side from the counted lot table with its corrections 5.7 (-24.1 to 35.0). All four read "can't tell".
  Salt Lake City's records are identical in the city file (2026-11-01) and the county file (2026-12-04).
