# TOD: is the measured gain partly homes moved within the city? (DRAFT plan, not locked)

Status: draft for Ryan, 2026-12-04. No counts have been run for these tests. Nothing in the tool changes from them
without Ryan's OK.

## 1. The question

Our effect for each place is (change at reform stops) minus (change at comparison stops), within ¼ mile of the stops,
in extra homes per 100 lot acres a year. Most comparison stops are in the same city as the reform stops.

Ryan's concern (2026-12-04): if the reform pulls building from the rest of the city to the reform stops, the comparison
stops lose building at the same time. The difference then counts the move twice: once as a gain at the reform stops
and once as a loss at the comparison stops. Kestelman (2025, Harvard, Los Angeles TOC) finds a broad incentive program
raised applications but not total permits, which is the kind of result that would point this way.

## 2. What we already know (tests of 3 November 2026, CAUSAL_FRAMEWORK_PLAN.md and NET_EFFECT_RESULTS.md)

- The ring just outside the rezoned land did not lose building in any place.
- Counting every lot within 1 mile keeps the pooled gain positive: 9.6 extra homes per 1,000 city homes over 5 years
  (90% range 1.5 to 22.1). 6 of 11 places lose part of the ¼-mile gain farther out.
- Whole-city permits against similar cities cannot see effects this size. District gains are 37 to 563 homes a year;
  city-to-city swings are thousands.
- Not yet tested: whether the comparison stops themselves dipped.

## 3. Which places have comparison stops outside the reform city (design check, no counts)

Comparison stops within ¼ mile in the current lot tables:

| Place | Comparison stops | In another city |
|---|---|---|
| Chicago 2015 | 74 | 73 (Evanston, Oak Park, Blue Island and others) |
| Seattle Mount Baker 2014, Othello 2012 | 10 each | 2 (Tukwila, SeaTac) |
| Austin, Charlotte, Denver, Portland, Salt Lake City, Saint Paul | 1 to 27 | 0 |
| New York, Philadelphia | other stations in the same city | 0 |

So Chicago already uses outside-city comparison stops. For the rest, outside stops must be added.

## 4. Tests

### S1. Outside-city comparison stops

- Add same-type stops in other cities of the same metro, using parcel data already on disk or from the same county
  sources:
  - Portland: MAX stops in Gresham, Beaverton, Hillsboro (tri-county taxlots, on disk).
  - Saint Paul: Blue and Green Line stops in Minneapolis (Hennepin parcels, on disk).
  - Salt Lake City: TRAX stops in other cities (UGRC housing unit inventory, statewide).
  - Seattle: more Link stops outside Seattle (King County parcels, on disk).
  - Denver: RTD rail stops in Aurora, Lakewood, Englewood and others (needs Adams, Arapahoe and Jefferson county
    parcels; new fetch, by script, terms checked first).
  - Not possible: Austin and Charlotte (no rail stops in other cities of the metro), New York and Philadelphia
    (no same-type stops outside the city).
- Measure each place's effect twice with the same code: in-city comparison stops only; outside-city only.
- **Reported number:** in-city effect minus outside-city effect, per place and pooled (equal weight over places with
  at least 3 outside-city stops), extra homes per 100 lot acres a year, with a 90% range from resampling stops.
- **Reading rule (fixed now):** pooled difference above 0 with its 90% range above 0: "shift shown". Range includes 0:
  "not shown". Below 0: "no sign of a shift". The size is reported in every case.

### S2. Did the comparison stops dip?

- For all 11 places: the comparison stops' change (after minus before) against the change in the rest of the metro
  outside the reform city, both in new homes permitted per 1,000 existing homes a year. The rest of the metro comes
  from Census Building Permits Survey place files (on disk, fetched by script).
- **Reported number:** comparison-stop change minus rest-of-metro change, per place and pooled, with a 90% range.
- **Reading rule (fixed now):** pooled value below 0 with its 90% range below 0: "comparison stops dipped". Otherwise
  "no dip shown". Size reported in every case.
- Caveat stated in advance: stops and whole suburbs differ in many ways, so this is a check, not a clean control.

### S3. Power check before any pooled whole-city study

- Using the fake-reform spread from the 3 November whole-city test, compute the smallest pooled 11-place effect the
  whole-city design could detect, against the size of the measured station-area gains.
- If the smallest detectable effect is more than twice the gains, stop and report "the whole-city data can't answer
  this". Otherwise run S4.

### S4. Pooled whole-city study (Ryan, 2026-12-04: closest to the LA paper's concern)

- The question the LA paper asks: did the city's total permits rise, or did building only move? S1 and S2 look near
  stops; S4 looks at the whole city.
- All 11 reform cities in one comparison against similar cities without a reform: whole-city new homes permitted per
  1,000 existing homes a year, after minus before, from Census Building Permits Survey place files (fetched by
  script). Comparison cities matched by size and pre-reform permit rate, as in the 3 November whole-city test.
- **Reported number:** pooled whole-city net effect, and the share of the measured station-area gain it covers
  (net ÷ gain), with a 90% range from fake reform years in non-reform cities.
- **Reading rule (fixed now):** net ÷ gain with its 90% range above 0.5: "mostly new homes". Range below 0.5:
  "mostly moved". Range spanning 0.5: "can't tell", stated in those words.
- Runs only if S3 passes.

### What these tests can and can't settle (stated in advance)

- S1 removes losses at in-city comparison stops, but not moves from suburbs into the city.
- S2 is a supporting check, not a clean control.
- S4 is the only test of total city building. It may be too noisy to answer; S3 says so first.
- A likely honest outcome: "the effect holds against outside-city stops; whole-city data can't confirm or rule out a
  shift". That would be said on the How sure page in those words.

## 5. What we would do with the results

- If S1 or S2 shows a shift, offer a comparison scenario "net of moves within the city": the central line with the
  measured shift removed, place by place. Ryan decides whether it goes in the tool and how it is labelled.
- If neither shows a shift, add one line to the How sure page saying what was tested and found.
- Anything decided after seeing results is labelled post hoc.

## 6. Order and time

1. S3 (an hour, no new data); S4 only if S3 passes (a few hours).
2. S2 (a few hours, no new data).
3. S1 (a day or more; Denver needs new county parcel downloads).

The audit thread reviews this plan and the code before the counted runs.
