# Strict rapid-bus stop standard: locked plan (2026-12-14)

Status: plan only, locked before computing. Nothing here is computed or applied until the audit clears it and the
owner picks a tier. Builds on the stop layer of `docs/tod/STATEWIDE_LAND_SCALE_PLAN_2026-12-14.md` ("Stop layer fix":
NTM stops located in Wisconsin, any agency).

Owner's words (2026-12-14, 21:37 UTC): "we should hold bus stops to a very high standard in order to qualify."

## 1. What counts today

| System | Kind | Today's test | Stations (75 m merge) |
|---|---|---|---:|
| The Hop (Milwaukee) | streetcar, rail | NTM route type, rail | 11 |
| Kenosha streetcar | streetcar, rail | NTM route type, rail | 5 |
| Metra UP-North, Kenosha station | commuter rail | NTM stop type, rail (added with the location layer) | merges into a streetcar station |
| MCTS CONNECT 1 (CN1) | bus | NTM stop within 30 m of a CN1 route line | 31 |
| Madison Metro Rapid Route A | bus | NTM stop within 30 m of a Route A line | 57 |

Rail and streetcars need no bus test in any tier below. Only the two bus systems change.

## 2. The federal sources: what they do and don't say

Checked from the sources' own documents (read only; no data fetched).

- **NTD has a Bus Rapid Transit mode, "RB".** NTD Policy Manual 2024 (Full Reporting), "Modes and Types of Service
  (Form P-20)". RB is a fixed-route bus system that meets all five of these:
  1. over 50% of its route in a separated right-of-way dedicated to transit at peak;
  2. defined stations that are accessible, sheltered and give schedule information;
  3. active signal priority (or queue-jump lanes);
  4. short-headway two-way service: weekdays at most 15 minutes all day (or 10 at peak and 20 otherwise) over at
     least 14 hours; weekends at most 30 minutes over at least 10 hours;
  5. a separate brand for stations and vehicles.
  The NTD glossary adds that agencies "typically" use off-board fares. That is not a test.
- **NTD reports by agency and mode, not by route.** Service data (Agency Mode Service) is one row per agency, mode
  and type of service. So "reports RB" tells us that an agency runs some BRT. It does not say which routes or stops.
- **NTD Reportable Segments (Form P-40)** is segment-level. Each row is one fixed-guideway or high-intensity busway
  segment, with mode, segment type (for bus modes: exclusive lanes, HOV, mixed traffic, ...), a "Statutory BRT" field
  for RB, length, and begin and end points. Source: data.transportation.gov "2025 NTD Annual Data - Reportable
  Segments" (depa-z348), public domain. **The begin and end points are text** (cross streets or mileposts), not
  geometry. Turning them into lines on a map would mean geocoding free text, which is not a clean scripted step.
- **The NTM marks BRT routes as plain bus.** In our NTM routes layer both CN1 and Route A are `route_type` 3, "Bus"
  (checked on disk). The NTM has no BRT flag, no stop-to-route table and no stop times. Its stops carry `ntd_id`,
  `location_type` and `parent_station` only.

The deck's unchecked answer is therefore right on both points, with one correction: the NTD's own-lane miles are
reported per segment (P-40), not only as an agency total, but the segments have no geometry.

**A rule that works for any state**, from federal sources only:

> A bus stop qualifies if (a) its agency reports mode RB in the NTD, and (b) the stop is a boarding point of the
> agency's route that the NTD RB service runs on.

Part (a) is a clean scripted join on `ntd_id`. Part (b) has no federal route link. The plan proposes the only
any-state bridge that does not need hand coding: the route with the agency's RB service is the agency's NTM route
whose stops have NTM `parent_station` stations (BRT stations are usually coded as stations with platforms). This works
only where the agency codes stations in its GTFS, so it must be checked per agency, and it is reported, not trusted
blind. Where (b) can't be met, the agency's stops don't qualify, or qualify as a labelled exception (section 4).

### Can the NTM flag BRT? Is (A) testable from national data?

- **The NTM can't flag BRT.** Its route type follows GTFS, where BRT is plain bus (3). There is no BRT field. So, on
  the NTM alone, the "BRT cannot be identified" reading of a rival repo (Permit Horizon, rail, streetcar and ferry
  only; unverified survey of Dec 14) is right.
- **Rail-only is common in peer work.** In the same unverified survey, Hawaii and Turnout are rail-only. Stateframe
  counts BRT stations plus any bus every 15 minutes or better. Headroom (RI) uses the state law's own frequent stops.
  None of them requires own lanes.
- **BRT can be flagged nationally only by joining the NTD** (mode RB, agency level) to the NTM on `ntd_id`. Route
  and stop still need the part (b) bridge.
- **Own lanes (A) can't be tested at stop level from allowed, scripted national data.**
  - The NTD P-40 segments say how many miles are exclusive lanes, but not where they are on a map.
  - A route-level share needs the segment miles matched to a route, which is text matching. That is not clean.
  - So, plainly: **(A) is not testable from allowed, scripted national data today.** It either collapses to (C)
    (rail and streetcar only), or keeps bus systems only as a labelled exception based on the NTD's "Statutory BRT"
    field at agency level.

## 3. The tests and their sources

| Test | Data source | Allowed and scripted? |
|---|---|---|
| T1 Served by the rapid route (trips of that route stop there) | MCTS GTFS on disk (Mobility Database copy, MCTS terms); Hop and Kenosha GTFS on disk | Yes for CN1. Streetcars need no test. |
| T1 for Madison Route A | Madison Metro GTFS | **No: barred (AQ-045).** See section 4. |
| T2 Agency reports RB mode | NTD Agency Mode Service (FTA, public domain) | Allowed; needs a new scripted fetch (owner's OK). Not yet checked whether MCTS (50008) or Madison (50005) report RB. |
| T3 Defined stations | NTM `location_type` 1 / `parent_station` | Allowed, on disk. Madison: 19 stations with 38 child stops in NTM. MCTS: none coded (0 of 3,696). So this test fails CN1 by coding, not by fact. |
| T4 Short headway, NTD definition (15 min all day over 14 h weekdays; 30 min over 10 h weekends) | CN1: MCTS GTFS on disk. Route A: NTM `route_desc` text | CN1: yes. Route A: the text says at least every 15 min Monday to Saturday daytime and every 30 min evenings and Sundays. It does not state the span, so the 14-hour test can't be confirmed from it. |
| T5 Own lanes (over 50% separated right-of-way) | NTD Reportable Segments, segment type and "Statutory BRT" | Allowed (public domain), but needs a fetch, and the segments are text without geometry. It works at route level (sum the agency's RB exclusive-lane miles against the route length); it can't say which stops sit on own lanes. |
| T6 Off-board fares | none | **No allowed data.** GTFS fares don't state where fares are paid; the NTD has no field. Not hand coded. |
| T7 Signal priority, branding | NTD RB definition only | No stop or route data. Covered only by (a), "agency reports RB". |

## 4. Madison Route A without its GTFS

Options checked for a scripted, allowed "served by Route A" test:

1. **NTM route-stop links:** none exist (section 2).
2. **Mobility Database copy of Madison's feed:** it is the same agency file, so the AQ-045 licence question applies to
   it unchanged. Not used.
3. **City of Madison open GIS (maps.cityofmadison.com, Public/OPEN_DATA_TRANS):**
   - layer 63, "Metro Ridership by Route Stop" (fall 2023), gives one point per route and stop with a `Route` field;
   - MPO/Metro_Transit_Service has stops and route patterns "developed from GTFS".
   Both are derived from the same GTFS. The open-data portal shows a "Custom License" that has not been read. So their
   terms do not pass yet. This needs the owner or office hours, like AQ-045 itself.

None passes today. The two options for the owner:

- **M1 (recommended): Route A doesn't qualify as bus rapid transit until it can be checked.** It stays out of every
  bus tier. This is the strict reading of "a very high standard". The text says that Madison's stations are out for
  lack of an allowed check, not because they fail it.
- **M2: Route A qualifies as a labelled exception.** It is kept on today's test (near the line), plus T3 where NTM
  codes stations. It is labelled "not checked: Madison's schedule file is barred" everywhere it is shown.

M1 is recommended because a labelled exception sits in the central line. The owner asked for a high bar, and M2 would
give Madison, the largest share of the acres, a lower one than Milwaukee.

## 5. The owner's three choices

- **(A) Own-lane BRT stations only.** Not testable from allowed national data (section 2). As defined below, it
  either becomes (C) or needs a labelled agency-level exception.
  A bus stop qualifies if T1, T2 and T5 all pass: served by the route; the agency
  reports RB; and the NTD segments show more than half of the route in separated right-of-way.
  - CN1: T1 from GTFS. T2 and T5 need the NTD fetch.
  - Route A: fails T1 under M1. Under M2 it needs T2 and T5 from the NTD fetch.
  - Stops can't be checked one by one for lanes (no segment geometry), so the test is per route.
- **(B) Federal BRT station standard.** A bus stop qualifies if T1, T2, T3 and T4 all pass: served by the route; the
  agency reports RB; it is a coded station; and it meets the NTD headway test. Off-board fares (T6) have no allowed
  data, so they are not part of the test, and the text says so.
  - CN1: T3 fails as coded (MCTS codes no stations in GTFS). So under (B) CN1 qualifies only if the owner accepts
    "agency reports RB" (T2) in place of T3 for agencies that code no stations. That is a choice for the owner;
    without it, CN1 is out.
  - Route A: fails T1 under M1. Under M2 it is checked on T2, T3 (19 coded stations) and T4 (span unconfirmed).
- **(C) Rail and streetcar only.** No bus stops. Earlier estimate: 1,313 homes; 1,318 with Metra.

## 6. What will be reported (after the audit OK)

Stations, statewide ¼-mile acres and the central line for each tier, all on the NTM location layer:

| Tier | Built from | Earlier estimate (not final) |
|---|---|---:|
| All qualifying today (location layer) | build_tod_stops.py as of this branch | 10,302 |
| Served-by only (T1 for CN1; Route A per M1 or M2) | GTFS on disk | 10,007 with Route A kept (M2-like); M1 not yet run |
| (A) Own-lane BRT | T1 + T2 + T5 | needs the NTD fetch |
| (B) Federal BRT station standard | T1 + T2 + T3 + T4 | needs the NTD fetch for T2 |
| (C) Rail and streetcar only | no bus | 1,313 (1,318 with Metra) |

- Central = e × acres / 100 × 5, with e = 34.2136. This is the same formula as today; only the stop set changes.
- The range scales as in the rail-only sensitivity.
- Tiers that need T2 or T5 are costed after the owner approves a scripted fetch of the two public-domain NTD tables.
  That fetch would add to `scripts/fetch_tod_transit.py`, with a manifest entry.
- If no fetch is approved, (A) is reported as "can't be built from allowed data". (B) is then reported without T2:
  served by the route, coded stations and headway only.

## 7. Not done

- No stop-by-stop hand coding of lanes, fares or stations.
- No Madison GTFS, nor any copy of it.
- Nothing here changes the PRs now open until the owner picks.

## Amendment 1 (2026-12-14): national BRT-stop tier, locked before compute

**Chosen after the 10,302 / 10,007 / 1,313 numbers were seen** (location layer / served-by estimate / rail only).
The owner approved this at 21:46 UTC: "have TOD try to do those 3 steps". It is a proposal tier and does not change
the tool's numbers until the owner picks.

**Does the NTM alone link routes to stops?** No, for any agency. The NTM stops layer has no route or trip field (its
fields are `ntd_id`, `stop_id`, names, coordinates, `location_type`, `parent_station`, `stop_type`). The routes
layer has shapes but no stop list. There are no stop times. So step 3 uses the route line, as the owner asked at
21:47 UTC. It is applied the same way to every agency, CONNECT 1 and Route A included, and needs no agency GTFS.

**The three steps**
1. **NTD RB agencies.** A script (`fetch_tod_transit.py --only ntd_rb`; public domain; its own manifest
   `manifest_ntd_rb.json`) fetches two tables from data.transportation.gov:
   - the 2025 Agency/Mode/Type of Service list (d4rg-zyxh), rows with mode RB;
   - the 2025 Reportable Segments (depa-z348), rows with mode RB.
   It also fetches the NTM route attributes (no shapes) of every RB agency, for the national match count.
   An agency qualifies if it reports mode RB with a service end date that is blank or in the future.
2. **Match the RB service to NTM routes by name.**
   - The agency's RB names are the words in its P-40 `segment_name` values: lowercase, 2 or more characters, minus
     the generic words (busway, exclusive, lane, lanes, bus, brt, rapid, transit, segment, street, st, avenue, ave,
     road, rd, blvd, drive, dr, north, south, east, west, nb, sb, eb, wb, and, the, of, to, from, at). The P-40
     table has no route field.
   - An NTM route of the same `ntd_id` with `route_type` 3 matches if its `route_short_name`, or a word of its
     `route_long_name` after the same filter, is one of those words.
   - Flags:
     - **clean**: exactly one route short name matches;
     - **check**: two or more match, or a match only through a long-name word;
     - **none**: no route matches. Then a route whose long name contains "BRT" or "Rapid" is listed as a candidate,
       still flagged "none".
   - Only **clean** matches qualify in the tier. **check** matches are reported, not counted, unless the owner says so.
3. **Stops on the route.** A stop qualifies if it is a boarding point of the same NTD agency within **X = 30 m** of
   that route's NTM line.
   - 30 m is today's `stops_near_routes` distance (`missing_middleware/tod/transit.py`), so the tier is
     like-for-like with today's rapid flag.
   - A tighter X wouldn't fix the known over-count. Local-route stops on the same street sit on the BRT line as
     closely as BRT stops do (CN1 runs along Wisconsin Avenue). So X stays 30 m. **X = 15 m** is reported beside it as
     a check, not used.
   - **Over-count check (report only):** for CONNECT 1, the share of line-rule stops that CN1 trips serve in the
     MCTS GTFS on disk (earlier: 33 of 77). That share is also applied to Route A as a labelled estimate, since
     Route A's own share can't be checked.

**Then, as now:**
- rail and streetcar stops are added;
- stations are merged at 75 m;
- the ¼-mile lot acres and s come from the same lot method;
- central = 34.2136 × statewide acres ÷ 100 × 5;
- range = the run's range ends × statewide acres ÷ (4,874.1 × 1.2269);
- results are reported beside 10,302, 10,007 and 1,313, each with its range.
- Nationally, the report counts RB agencies with clean, check or no match.

## Amendment 2 (2026-12-14): pass/fail test and Madison GTFS, stated before the verdict

Owner, 21:49 UTC: "if this pans out, great. but if it doesn't then we may need to drop back to rail and street car
only". Madison GTFS fetch approved (21:48 "we are promoting public transportation. - I think we can do read only
use"; 21:49 "yes").

Written after amendment 1's national match table was seen, before any verdict was reported.

**The BRT rule "pans out" only if every Wisconsin bus route that the tier counts passes all three tests:**
1. a **clean** NTD-to-NTM name match by amendment 1, step 2, for an agency reporting mode RB in the NTD 2025 list;
2. a **served-by** stop list from allowed GTFS (trips of that route stop there);
3. **peak headways of 15 minutes or better.** Weekday 7–9 am, the longest gap between departures in each direction
   at the route's busiest stop, from the same GTFS. A gap counts only if both trips are on the busiest weekday's
   service.

**If no route passes**, the bus part of the tier is empty, and the fallback is **rail and streetcar only**: The Hop,
the Kenosha streetcar and Metra's Kenosha station, all from the NTM location layer.

**Also reported, labelled, beside the verdict (not counted):**
- **Route A from Madison GTFS:** served stops (by step 2's GTFS rule) and headways, as amendment 1 sets out, even if
  its name match is not clean;
- **Route A within 30 m of the NTM line;**
- **CONNECT 1, served-by and line rule** (MCTS does not report mode RB in the NTD 2025 list).

**Madison GTFS:** fetched by script at run time into `data/raw/tod_transit/gtfs/50005_madison.zip`, with a manifest
entry. No feed copy and no per-stop list is committed. Served-by flags go to `data/processed/`. Only counts are
published.

**The rail-and-streetcar tier is costed in full as a ready main line:** central, range, upper and lower, each scaled
by its ¼-mile lot acres ÷ the statewide acres of the location layer (the lines are linear in acres).

## Results (2026-12-14; report only, no tool change)

Script: `scripts/report_tod_brt_tiers.py`. Inputs:
- the NTD 2025 RB rows and NTM route attributes (`fetch_tod_transit.py --only ntd_rb`);
- MCTS GTFS on disk;
- Madison GTFS, read-only (AQ-082; counts only; "Data provided under license granted by City of Madison, WI, Metro
  Transit.").

**Step 1, NTD RB agencies.** 27 agency rows report mode RB; 26 are still in service (Kansas City's RB ended
2025-10-14). In Wisconsin only Madison (50005) reports RB, from 2024-09-22, with 58 P-40 segments, all "Statutory BRT".
**MCTS (50008) does not report RB**, so CONNECT 1 fails step 1.

**Step 2, name match, nationally (26 agencies):**

| Flag | Agencies |
|---|---:|
| clean | 0 |
| check | 16 |
| none | 10 |

P-40 segment names are street or segment names, such as "E Washington EB 700", not route names. So route numbers
match by accident: Madison's words match its Route 60, not Route A. Madison is flagged **check**; Route A appears only
as a long-name "Rapid" candidate. Under the locked rule no Wisconsin route passes step 2.

**Step 3 and the tests, Wisconsin routes:**

| Route | Step 1 NTD RB | Step 2 match | Served-by (GTFS) | Peak 7–9 am weekday, longest gap by direction |
|---|---|---|---|---|
| Madison Route A | yes | check (not clean) | 84 of 138 line-rule stops (61%) | 16 and 15 min (2026-12-11): just misses the NTD 15-minute line |
| MCTS CONNECT 1 | **no** | not run | 33 of 77 line-rule stops (43%) | 10 and 10 min (MCTS feed, 2025-06-20) |

**Verdict against amendment 2: the BRT rule does not pan out.** No Wisconsin bus route passes all three tests. (Amendment 2 was written after the name-match table was seen.)
Route A fails the clean match and just misses the NTD 15-minute line (16 minutes in one direction). CONNECT 1 is not NTD RB. **The fallback is
rail and streetcar only.**

**Tiers (stations merged at 75 m; central = 34.2136 × acres ÷ 100 × 5; range = run ends × acres ÷ 299.0):**

| Tier | Stops | Stations | ¼-mile acres | Central | Range |
|---|---:|---:|---:|---:|---:|
| All qualifying today (location layer) | 267 | 104 | 6,022.2 | 10,302 | 3,857–16,863 |
| Served-by estimate (earlier, before location layer) | — | 95 | 5,852.9 | 10,012 | — |
| **BRT rule as locked = fallback: rail, streetcar and Metra** | 52 | 17 | 770.2 | **1,318** | 493–2,157 |
| Rail and streetcar, no Metra | 51 | 17 | 767.6 | 1,313 | 492–2,149 |
| Labelled: + Route A, 30 m of NTM line (M2) | 190 | 74 | 4,545.7 | 7,776 | 2,911–12,728 |
| Labelled: + Route A, 15 m of NTM line (check) | 178 | 75 | 4,556.2 | 7,794 | 2,918–12,758 |
| Labelled: + Route A served-by (Madison GTFS) | 136 | 63 | 4,395.6 | 7,519 | 2,815–12,308 |
| Labelled: + Route A served-by + CN1 served-by | 169 | 82 | 5,693.1 | 9,739 | 3,646–15,941 |
| Labelled: + Route A 30 m + CN1 served-by | 223 | 93 | 5,843.2 | 9,996 | 3,742–16,361 |

**Rail and streetcar, ready to build as the tool's main line.** Every line is linear in acres, so each is scaled by
770.2 ÷ 6,022.2 = 0.12789 (0.12746 without Metra):

| Line | All qualifying today | Rail, streetcar and Metra | Without Metra |
|---|---:|---:|---:|
| Central | 10,302 | 1,318 | 1,313 |
| Range | 3,857–16,863 | 493–2,157 | 492–2,149 |
| Leave one place out | 7,598–12,319 | 972–1,576 | 969–1,570 |
| Lower | 3,986 (2,296–5,832) | 510 (294–746) | 508 (293–743) |
| Upper | 12,804 (9,067–17,105) | 1,638 (1,160–2,188) | 1,632 (1,156–2,180) |

Building it in the tool means changing the stop flag (rail only) and rerunning the land scale, the model and the
bundles. Those runs give the final figures. Placement would shift to Milwaukee (The Hop) and Kenosha only, and Madison
would get no homes.
