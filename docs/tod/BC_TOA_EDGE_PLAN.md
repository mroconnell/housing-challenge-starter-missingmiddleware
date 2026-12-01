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

### Results, run 2026-12-01 (exploratory, not audited)

Unit for every effect and balance number: **extra net new homes permitted per 100 lot acres a year**, inside the
line minus outside, after minus before. Intervals are 90%, from 1,000 draws resampling station clusters (18 to 20
station clusters per edge). Before window: 2017-01-01 to 2023-11-30 (6.91 years). After window: 2024-07-01 to
2026-11-27, the latest issue date in the data (2.41 years). Main bandwidth 75 m. Summary file:
`reference/tod_bc_toa_edge.csv`.

**Short answer**

- No edge shows a detectable gain.
- The placebo line failed.
- So this design is too noisy here.
- Too early to judge the law.

**Main results by edge**

| Edge (what changes across it) | Effect (90% interval) | Balance: before-window gap (90% interval) | Balance pass | Lots inside / outside | Reading |
| --- | --- | --- | --- | --- | --- |
| 200 m (20 vs 12 storeys) | 11.7 (−35.4 to 76.0) | −27.4 (−71.4 to 8.7) | yes | 863 / 1,275 | no detectable change |
| 400 m (12 vs 8 storeys) | 73.6 (−26.4 to 200.8) | −14.8 (−35.6 to 1.9) | yes | 2,006 / 2,332 | no detectable change |
| 800 m (TOA vs outside) | −6.9 (−62.2 to 40.3) | −3.9 (−40.8 to 32.4) | yes | 2,486 / 2,627 | no detectable change |
| 1,200 m placebo (no legal change) | **−69.6 (−132.4 to −21.3)** | 13.8 (−9.4 to 43.2) | yes | 2,424 / 2,245 | **negative: placebo failed** |

**Permits and homes in each window (main sample, 75 m; new residential building permits; net homes)**

| Edge | Permits before, inside / outside | Permits after, inside / outside | Net homes before, inside / outside | Net homes after, inside / outside | Lot acres inside / outside |
| --- | --- | --- | --- | --- | --- |
| 200 m | 49 / 77 | 6 / 17 | 483 / 1,077 | 283 / 426 | 247 / 280 |
| 400 m | 147 / 174 | 29 / 68 | 231 / 595 | 1,280 / 526 | 463 / 390 |
| 800 m | 237 / 241 | 69 / 47 | 926 / 995 | 108 / 205 | 405 / 389 |
| 1,200 m | 199 / 202 | 58 / 56 | 798 / 448 | 72 / 532 | 353 / 343 |

A few large buildings carry most homes (for example 1,280 after-window homes inside the 400 m line come from 29
permits), so one project can swing an edge by 100 or more.

**Locked readings**

- **800 m, TOA versus outside:** no detectable change.
- **Dose (200 m and 400 m):** not seen; neither edge is positive.
- **Placebo:** failed. Per the locked rule, all three real edges are marked "placebo failed": the design finds a
  "negative effect" of about 70 where the law changes nothing, so it cannot separate a real effect of that size from
  noise in 2.4 years of Vancouver permits.
- **Robustness:** 40 m and 150 m estimates inside the main interval: 800 m both yes; 200 m only 40 m (150 m gives
  84.4); 400 m only 150 m (40 m gives 214.0, interval 45.4 to 458.2, "positive"). The 25 m donut flips the 200 m and
  400 m signs to negative (−49.2, −27.8) and keeps 800 m negative (−13.7). The estimates are unstable.

**Sensitivities (effect, 90% interval; all "no detectable change" unless noted)**

| Version | 200 m | 400 m | 800 m | 1,200 m placebo |
| --- | --- | --- | --- | --- |
| After window from 2023-12-01 | 22.0 (−26.0 to 86.1) | 55.4 (−29.8 to 160.3) | 1.3 (−48.5 to 44.6) | −58.7 (−112.3 to −17.0) |
| Homes created only (not net) | 11.7 (−35.8 to 75.5) | 74.4 (−25.7 to 201.5) | −7.5 (−62.5 to 39.8) | −76.5 (−146.5 to −23.2) |
| New residential permits per 100 lot acres a year | −0.4 (−2.1 to 1.2) | −2.8 (−5.8 to 0.0), fails balance | 2.6 (−1.2 to 6.1) | 0.4 (−2.1 to 2.8) |
| Distance to lot centre | −25.7 (−80.6 to 33.8) | −97.2 (−245.2 to 24.1) | −22.1 (−67.7 to 20.5), fails balance | −39.2 (−103.4 to 11.5) |
| Without Cambie stations | 22.0 (−35.2 to 93.5) | 95.7 (−16.2 to 240.8) | −18.2 (−92.9 to 42.5) | −94.9 (−187.1 to −22.1) |
| Cambie stations only | −61.4 (−167.2 to 61.5), fails balance | 35.0 (−143.3 to 361.0) | 7.0 (−73.9 to 68.5) | −27.1 (−99.4 to 40.2) |
| Without downtown stations | −32.9 (−72.7 to 9.9) | 12.0 (−60.9 to 108.2) | −0.8 (−36.0 to 35.0) | −61.8 (−133.5 to −7.0) |
| Owner's literal rule (planned stations, bus loops kept) | 10.3 (−34.8 to 67.4) | 69.5 (−25.9 to 182.0) | −5.6 (−58.3 to 40.1) | −67.7 (−128.9 to −15.5) |
| Broadway Plan included | 1.2 (−38.2 to 46.1) | 89.0 (2.5 to 194.1), positive but fails balance | −1.2 (−47.6 to 38.9) | −58.8 (−109.7 to −16.0) |

**Context only (not combined):** the project's US edge test found a pooled 88.2 extra homes per 100 lot acres a year
(90% interval 50.8 to 129.1) at district lines where land was already rezoned. Vancouver's 800 m TOA line gives −6.9
(−62.2 to 40.3) after 2.4 years. The designs differ: Vancouver's TOA is not a rezoning (owners must still apply),
and the US windows were longer.

**Data checks**

- Permits read: 8,655 new residential building permits in the before window and 2,673 in the after window
  (city-wide); 4,874 and 1,573 dwelling demolition permits.
- Homes read from text: before window 74 by "total of", 576 by a count, 7,809 by category, **196 unread (2.3%)**;
  after window 43, 730, 1,590, **310 unread (11.6%)**. More after-window permits use categories with no default
  ("Apartment", "Townhouse") and no number in the text, so after-window homes are under-counted more than
  before-window homes. This affects both sides of each line; it would bias an edge only if unread permits sit more on
  one side.
- Permits with no map point (not linked): 146 before, 18 after. Every permit with a point fell in or within 30 m of
  a lot.
- Lots: 98,958 kept (581 with centre in a park, 137 under 30 m² or over 20 ha dropped); main sample 88,624 after
  dropping 6,749 lots in the Broadway Plan box, 7,626 within 950 m of a planned Broadway station and 1,806 within
  550 m of a bus loop (overlapping groups).
- Station points: the regulation's points sit 1 to 110 m from the City's open station points (Vancouver City Centre
  110 m, Granville 76 m, Langara 75 m). Gilmore and Bridgeport are outside the City layer, as expected.

**Deviations and run notes (labelled)**

- **Deviation (fix after the first run):** the text reader took street addresses ("1020 … St – dwelling unit"), a
  builder's company name ("360 … Homes Ltd") and sleeping units (shelter-type rooms) as home counts. Fixed: a match
  is dropped if a street word sits between the number and "units", if "unit" is singular and the number is above 1,
  if "Ltd/Inc/Corp" follows, or if the units are sleeping or housekeeping units. First-run main results (before the
  fix): 200 m 15.4 (−31.2 to 80.0); 400 m 70.9 (−28.8 to 198.6); 800 m −5.5 (−60.4 to 42.8); 1,200 m placebo −63.2
  (−123.9 to −15.5). No reading changed.
- **Implementation detail:** site, excavation and below-grade permits feed the "only if larger" rule whether their
  homes came from a number or a category.
- **Run environment:** the project's `.venv` interpreter is missing (it points at Homebrew `python@3.14`, which is
  no longer installed). The script uses the standard library only and was run with Homebrew Python 3.13 (`-I`).
- The City report PDF could not be saved (the site blocks scripted downloads); its dates were read through a web
  reader and are listed in `data/raw/tod_bc_toa/manifest.json` under "not_saved".
- Lots near Burnaby's Patterson station (not in the regulation, so no point on disk) may have slightly wrong 1,200 m
  placebo distances near Boundary Road.
