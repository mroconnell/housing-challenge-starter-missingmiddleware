# BC Bill 47 transit-oriented areas: Vancouver edge test (plan)

**Status: exploratory, not audited, owner-requested** (Ryan, 2026-12-01 19:29: "Run it now with the 2.5 year look
specifically on BC"). Rules below were written and committed on 2026-12-01 **before any permit count was made**.
Script: `scripts/run_tod_bc_toa_edge.py`. Output: `reference/tod_bc_toa_edge.csv` (summaries only: no addresses,
permit numbers or parcel ids). Raw files: `data/raw/tod_bc_toa/` with `manifest.json`.

What was looked at before locking (no counts): the dataset field lists, the list of permit "type of work",
"property use" and "specific use" category names, the first 15 new-building permit descriptions returned by the API
(to design the unit reader below), the parcel layer's geometry types, and the station table. No permit was counted by
place, window or distance.

## Caveats (stated up front)

- **Short after window.** Only about 2.4 full after-years (July 2024 to late Nov 2026). The project's own TOD
  build-up showed most gains in year 3, so a null result here is weak evidence.
- **The TOA law is not a rezoning in Vancouver.** The City's news release of 2024-06-26 says the by-law "is not
  itself a rezoning": owners must still apply to rezone. So a TOA home needs a rezoning, then a development permit,
  then a building permit, all inside the after window to be counted here.
- **Parking changed at the same time,** but city-wide: on 2024-06-26 Council removed minimum parking for all land
  uses across the whole city (already gone downtown since 2018 and in the West End and Broadway Plan since 2023).
  So parking rules do not differ across the 200 m, 400 m or 800 m lines after June 2024. Before that they did not
  differ either, except where the downtown and Broadway rules applied.
- **Market slowdown.** Vancouver's market slowed in 2024–2026. The after-minus-before, inside-minus-outside
  comparison (difference in discontinuities) nets out trends common to both sides of a line, but not trends that
  differ by distance from stations.
- **Other city-wide changes in the windows:** R1-1 multiplex zoning (up to 6 homes per standard lot, Oct 2023) and
  the Bill 44 small-scale multi-unit rules apply on both sides of each line.
- **Vancouver only.** One city, 22 open stations, so clusters are few and intervals wide.
- **Homes are read from free text** (see Outcome). The permit data has no unit-count field.

## Dates (confirmed from primary sources, 2026-12-01)

| Event | Date | Source |
| --- | --- | --- |
| Bill 47 royal assent | 2023-11-30 | BC Legislature Progress of Bills (4th session, 42nd Parliament): Bill 47, third reading and royal assent Nov. 30, S.B.C. 2023 c. 48 |
| Province designates 20 Vancouver TOAs (interim), heights and densities in force | 2023-12-07 | B.C. Reg. 266/2023 (deposited and effective 2023-12-07); City report says these "took effect immediately" |
| Vancouver TOA rules (tiers, station points) | 2023-12-07; schedule amended 2024-06-30 | B.C. Reg. 265/2023 as amended by B.C. Reg. 267/2023 |
| City report on TOAs | report dated 2024-06-12, meeting 2024-06-26 | council.vancouver.ca/20240626/documents/cfsc1.pdf |
| Council adopts TOA Designation By-law (all 29 TOAs) and city-wide end of parking minimums | 2024-06-26 | City news release 2024-06-26 |
| TOA By-law in force; 9 remaining TOAs (incl. downtown stations, Commercial–Broadway, Main Street, Gilmore, 2 bus exchanges) | 2024-06-30 | By-law s. 4 (report Appendix A); regulation deadline |
| TOA Rezoning Policy | approved with the by-law in June 2024 (report Rec. B: brought forward "after enactment") | City report |

Note: the City report says the Bill "received Royal Assent in December"; the Legislature's own record says
2023-11-30. We use the Legislature's date.

The law, B.C. Reg. 265/2023: tier 1 parcels 200 m or less from a rail station, 5.0 floor-space ratio (FAR) and
20 storeys (the City's rezoning policy raises tier 1 to 5.5 FAR); tier 2, 200–400 m, 4.0 FAR, 12 storeys; tier 3,
400–800 m, 3.0 FAR, 8 storeys. Bus exchanges: 200 m and 400 m tiers. **A parcel cut by a boundary counts as wholly
inside** (s. 2(2), s. 4(3)). Distances are measured from the station points listed in the regulation's schedule.

## Data

| Data | Source | Licence |
| --- | --- | --- |
| Issued building permits, 2017 on (issue date, type of work, use categories, description, geocoded point) | City of Vancouver open data `issued-building-permits` | Open Government Licence – Vancouver (not share-alike) |
| Property parcel polygons (lot areas) | City of Vancouver open data `property-parcel-polygons` | Open Government Licence – Vancouver |
| Station points (main) | B.C. Reg. 265/2023 schedule (longitude, latitude of each prescribed station) | BC Laws, King's Printer; legal text, facts only used |
| Station points (check) | City of Vancouver open data `rapid-transit-stations` | Open Government Licence – Vancouver |
| Parks (to drop park parcels) | City of Vancouver open data `parks-polygon-representation` | Open Government Licence – Vancouver |
| Street intersections (to place the Broadway Plan box) | City of Vancouver open data `street-intersections` | Open Government Licence – Vancouver |

No OpenStreetMap. No Broadway Plan or Cambie Corridor boundary file is published as open data (checked the full
catalogue of 216 datasets), so both are approximated (below, labelled).

## Outcome

**Net new homes permitted per 100 lot acres a year, by permit issue date.** The permit data has **no field for units
created or lost**, so both are read from the permit text with fixed rules:

- **Created:** permits with type of work "New Building" and property use including "Dwelling Uses" or "Live-Work
  Uses".
  1. If the description says "total of N … units/homes", N.
  2. Else the largest N in "N [up to 3 words] units", "N dwelling units", "N residential units", "N homes" (N
     written as digits or one to ten; "lock-off unit", "storey", "parking" never count; N above 1,500 ignored).
  3. Else by specific-use category (largest over the permit's categories): single detached house, laneway house,
     infill single detached, infill, freehold rowhouse, dwelling unit, caretaker unit, micro dwelling, secondary
     suite: 1; single detached with secondary suite, 1FD with family suite, principal unit with lock-off: 2; duplex,
     infill duplex, infill two-family, 2FD on multi-building sites: 2; duplex with secondary suite: 4. Any other
     category (multiple dwelling, apartment, townhouse, mixed-use, conversion, seniors, modular, group residence)
     with no number in the text: 0 and counted as "unread"; the share of unread permits is reported.
- **Lost:** permits with type of work "Demolition / Deconstruction" and property use including "Dwelling Uses",
  read with the same three steps.
- **Double counting of staged projects:** on one parcel in one window, identical numbers read by steps 1–2 from
  different permits count once; a number read from a site, excavation or below-grade permit (text has "below grade",
  "site permit", "project site" or "site work") is used only if larger than the sum of the parcel's other permits in
  that window (then it replaces that sum).
- **Main = net (created − lost).** Sensitivities: created only; count of new residential building permits.
  Additions and conversions that add suites are not counted (no reliable text pattern).
- Each permit point is put in the parcel polygon that contains it; if none, the parcel whose nearest edge is within
  30 m; else unlinked (count reported). Permits with no point are unlinked.

## Windows

- **Before:** 2017-01-01 to 2023-11-30 (6.92 years).
- **After (main):** 2024-07-01 to the latest issue date in the data. Dec 2023 to June 2024 left out (20 TOAs live
  from 2023-12-07, the other 9 from 2024-06-30).
- **After (sensitivity):** 2023-12-01 to the latest issue date.
- Rate per lot = homes in window ÷ window years.

## Lots and distance

- **Lots:** all parcel polygons. Dropped: area under 30 m² (slivers) or over 20 ha; parcels whose centre point is in
  a park polygon. Lot acres from the polygon (local flat projection, metres; holes removed).
- **Distance (main):** shortest distance from the station point to the parcel polygon (0 if the point is inside),
  matching the regulation's "parcel cut by the line counts as inside". Sensitivity: distance to the parcel's centre
  point.
- **Stations used:** the 22 open rail stations in the regulation's schedule (20 in Vancouver plus Gilmore in Burnaby
  and Bridgeport in Richmond, whose 800 m circles reach into Vancouver). All were open for the whole study period
  (2017 on). **Not used for distance:** the 5 Broadway Subway stations not yet open (Arbutus, South Granville,
  Oak–VGH, Mount Pleasant, Great Northern Way–Emily Carr) and the 2 bus exchanges (Dunbar Loop, Kootenay Loop).
- **Added at lock (labelled):** the not-yet-open Broadway stations and the bus exchanges have legal TOAs of their
  own. So in the main version, lots within 950 m of a planned station (800 m + the largest bandwidth) or within
  550 m of a bus exchange (400 m + 150 m) are dropped, since their treatment does not follow distance to an open
  station. Sensitivity: the owner's literal rule (not dropped).
- **Cluster:** each lot's nearest open station.

## Edges and estimator (difference in discontinuities, as Test 2 of `CAUSAL_FRAMEWORK_PLAN.md`)

| Edge | Inside (more allowed) | Outside (less allowed) | Reading |
| --- | --- | --- | --- |
| 200 m | tier 1: 20 storeys, 5.0 FAR | tier 2: 12 storeys, 4.0 FAR | dose |
| 400 m | tier 2: 12 storeys, 4.0 FAR | tier 3: 8 storeys, 3.0 FAR | dose |
| 800 m | tier 3: 8 storeys, 3.0 FAR | outside TOA | TOA versus outside |
| 1,200 m (placebo) | outside TOA | outside TOA | should be about 0 |

- For edge c and bandwidth h: inside lots have distance in [c − h, c]; outside lots in (c, c + h].
- Each side's rate = 100 × Σ(after homes ÷ after years − before homes ÷ before years) ÷ Σ lot acres (ratio of sums,
  as Test 2). **Effect = inside rate − outside rate**, in extra net new homes per 100 lot acres a year.
- **Bandwidths:** main 75 m; sensitivities 40 m and 150 m.
- **Donut:** main with lots within 25 m of the line dropped (Test 2's donut).
- **Balance (Test 2 rule a):** before-window rate, inside − outside, at 75 m; passes if its 90% interval includes 0.
- **Intervals:** 1,000 bootstrap draws resampling station clusters with replacement (seed 20261201); 90% =
  5th to 95th percentile of draws. A side with no acres in a draw makes that draw missing (count reported).
- **Minimum:** an edge is estimable if each side has at least 20 lots at 75 m.

## Overlaps

- **Broadway Plan** (adopted June 2022, in effect 2022-09-01): main drops lots whose centre point is inside the plan
  area; sensitivity keeps them. **Approximation (labelled):** the City describes the area as Vine Street to Clark
  Drive, 1st Avenue to 16th Avenue; we use the box between those streets, placed from the City's open
  street-intersection points (west −123.1579, east −123.0775, south 49.2568, north 49.2709). The real boundary is
  not a box.
- **Cambie Corridor Plan:** no open boundary. **Approximation (labelled):** lots whose nearest open station is King
  Edward, Oakridge–41st Avenue, Langara–49th Avenue or Marine Drive are flagged "Cambie stations". Main includes
  them; reported with and without.
- **Also reported (added at lock):** without the 6 downtown peninsula stations (Waterfront, Burrard, Granville,
  Vancouver City Centre, Yaletown–Roundhouse, Stadium–Chinatown), where existing zoning often already allows more than
  the TOA minimums.

## Reading rules (locked)

- **Per edge:** "positive" if the main 90% interval is above 0, "negative" if below 0, else "no detectable change".
  An edge failing balance is reported but marked "not usable".
- **800 m edge** answers "TOA versus outside". **200 m and 400 m edges** answer "does more allowed density add more
  homes" (dose); "dose seen" only if both are positive and pass balance.
- **Placebo (1,200 m):** passes if its 90% interval includes 0. If it fails, the real edges are marked "placebo
  failed" in the summary.
- **Robustness (reported):** 40 m and 150 m estimates inside the main 90% interval or not; donut sign.
- **Context only:** one line comparing with the project's US edge result (pooled 88.2 extra homes per 100 lot acres
  a year, 90% interval 50.8 to 129.1). Not combined with it.

## Results

(Appended after the run, below this line. Any change from this plan is labelled "deviation".)
