# Transit-oriented density (TOD): model and assumptions

Master copy for the TOD section of [MODEL_AND_ASSUMPTIONS.md](../MODEL_AND_ASSUMPTIONS.md). Last updated 2026-12-14 (team-coded zoning tables dropped, owner 2026-12-14; AQ-075, upper back to the average scaled to 15%, the 2×2 readings as what-ifs; AQ-072, lines from the causal framework; AQ-071, option D; earlier AQ-068 to AQ-070, AQ-053, AQ-054, AQ-057). Option D plan and log: [OPTION_D_PLAN.md](OPTION_D_PLAN.md); causal framework: [CAUSAL_FRAMEWORK_PLAN.md](CAUSAL_FRAMEWORK_PLAN.md). Decisions: AQ-044 to AQ-051 in [ASSUMPTIONS_AND_QUESTIONS.md](../ASSUMPTIONS_AND_QUESTIONS.md). Detail: [GATE3_PACKET.md](GATE3_PACKET.md), [MODEL.md](MODEL.md).

## 1. Purpose and scope

The tool estimates how many more homes would be permitted in Wisconsin over 2027–2031 if the state passed a transit-oriented density law. Since AQ-071 (owner, 2026-11-02) the modelled law is **option D, the transit district mandate**: by-right apartment districts on over 15% of the lot acres within ¼ mile of qualifying rail, streetcar and commuter rail stations. A qualifying station is a passenger stop on a rail, light rail, streetcar or commuter rail line listed in the federal National Transit Map. Closed, abandoned and freight-only stations are not listed there, and Amtrak intercity stations do not count. Stops within 150 m of each other count as one station, with the ¼ mile measured from its centre. Bus stops do not count, including bus rapid transit such as Madison's Rapid Route A and Milwaukee's CONNECT 1. In Wisconsin today they are the stations of The Hop and the Kenosha streetcar, and Metra's Kenosha station (commuter rail counted at the rail rate). The district allows up to 85 ft (7 stories) and has no parking minimums (wording by the owner, 2026-12-14: "let's call it 85 feet (7 storeys) and remove parking minimums", and 2026-12-15: "'rail, streetcar and commuter rail stations' works", "the word 'qualifying' might be important here so it's not an abandoned rail station", "maybe we should say 'over 15%'"; the lines did not change). It replaces the earlier benchmark law (SB 79-style heights and floor area on about 71% of the lots within ¼ mile), whose lines are kept as what-ifs.

- **Outcome:** housing units in issued building permits, compared with current law in the same places. Not completed homes.
- **Law start:** a stylized 1 January 2027.
- **Scope of the reform:** the reform is modelled on its own. The district has no parking minimums. 7 of the 11 studied places cut parking minimums in the district at the same time (5 fully, 2 partly), and 2 more already had none near stations; their median height after rezoning was about 80 ft. So the measured effect is rezoning together with parking relief, and full removal goes a bit beyond the typical studied place.
- **Where it applies:** the district is within ¼ mile of streetcar and rapid bus stations (6,394 lot acres: Madison 3,647, Milwaukee 1,564, Wauwatosa 614, Kenosha 265, Shorewood Hills 161, Sun Prairie 93, Burke 47, Blooming Grove 2). Results are counted, against current law, in the station areas: within ½ mile of streetcar and rapid bus stations, and within ¼ mile of bus routes with service every 15 minutes or better at the morning peak.
  - That covers 313,564 of Wisconsin's 2,727,726 homes in the 2020 census (11.5%).
  - 98.7% of those homes are in Milwaukee County and Dane County.

**Shared reporting units (AQ-054).** For comparison across reforms, the TOD scenarios are restated against the statewide all-housing baseline and on Wisconsin's ACS 2020–2024 home count. These figures are not stacked or added to the other reforms.

| Scenario | Extra homes permitted a year, statewide | As a share of the statewide all-housing baseline (118,148 homes over 2027–2031; shared baseline v6) | As a share of Wisconsin's 2,778,572 homes (ACS 2020–2024) |
| --- | --- | --- | --- |
| Lower: the rezoned parcels' own gain only (3,958 over five years) | about 792 | 3.4% | 0.14% |
| Central: the average district place, across about 12% of lots within ¼ mile of transit (10,230) | about 2,046 | 8.7% | 0.37% |
| Upper: the average district place, scaled up to 15% of lots within ¼ mile of transit (12,714) | about 2,543 | 10.8% | 0.46% |

The station-area shares (1.3%, 3.2% and 4.0% of the 313,564 homes near stops) stay on the 2020 census count, because the station areas are built from census blocks.

History (2026-12-14): on shared baseline v5 the all-housing baseline was 125,081 and the shares were 3.2%, 8.2% and 10.2%. The near-stop baseline was 15,343 (v6: 11,525).

**No median line for TOD.** A median line of real cases is shown only when a reform has at least 4 comparable cases. TOD shows none: its central is already the average of the 11 district places.

## 2. Core assumptions and their rationale

- **What counts as a "major transit stop" (AQ-044, AQ-047).** The main definition is rail and rapid bus (the Hop and Kenosha streetcars, Milwaukee's CONNECT 1, Madison's Rapid Route A) plus any stop on a route running 4 or more trips an hour in one direction at 7:00–8:59 on weekdays.
  - The 15-minute test matches California, Colorado and most state laws, and every Wisconsin agency's own schedule can measure it.
  - Amtrak stations are excluded: they run far fewer than the 48 trains a day that California's SB 79 requires for commuter rail.
  - The distances (½ mile for rail and rapid bus, ¼ mile for bus) follow the state laws reviewed. No study measures how the building response falls off with distance.
- **The law (AQ-071; replaces AQ-047, AQ-049).** Option D: every city with a rail, streetcar or commuter rail station (The Hop, the Kenosha streetcar, Metra's Kenosha station; rail only since 2026-12-14, AQ-083) zones a by-right apartment district on **over 15% of the lot acres within ¼ mile** of those stations (owner's wording, 2026-12-15). The district allows up to 85 ft (7 stories) and has no parking minimums. No affordability mandate. The 15% follows what the training places used (owner: "base the district size on the benchmark policy which is based on what we have good data for ... 15% of lot acres within .25 miles of the stops is a good start", 2026-11-02). No site is picked: the district is spread at random over the ¼-mile land (owner: "I'd rather not pick specific sites but instead just show density in a radius of the TOD. But random is fine too."), so each lot there is in the district with probability 0.15. Land beyond ¼ mile counts zero. The main estimate uses the studied districts as they were: on average 12% of the lots and 18% of the lot acres within ¼ mile. No number changed with the word "over". The former law (65 feet, FAR 3.0 and 100 homes per acre within ¼ mile of a station; 55 feet beyond) is kept only for the what-ifs.
- **Evidence (AQ-071).** 11 US places whose reform covered under 30% of the lots within ¼ mile (Philadelphia, Chicago 2015, Seattle Mount Baker, Denver, Seattle Othello, New York, Salt Lake City, Saint Paul, Charlotte, Portland 2020, Austin), each measured as reform stops against similar comparison stops, before and after. Their districts averaged 12% of the ¼-mile lots. By the rule fixed before results, the central is the best model only if it beats the other places' average on hidden places; no model did (median error within ¼ mile: average 19.3, zero 28.1, best model 22.3; extra homes per 100 lot acres a year).
- **90% range (since 2026-12-14): 3,830 to 16,745 extra homes near stops over Years 1–5.** From the counted study-set
  run of 2026-12-11, set 1, the 11 original places ([STUDY_SET_RUN_2026-12-11.md](STUDY_SET_RUN_2026-12-11.md),
  `reference/tod_run_2026-12-11_headline.csv`; the scripted-only rerun of 2026-12-14 gave the same numbers). Fake laws,
  as for middle housing: in each of the 11 places, stops that got no reform were picked at random and treated as if
  rezoned, 10,000 times, with one shared city draw. The range is the real result, 10,230, minus the 95th and the 5th
  percentile of the fake results (21.40 and −21.79 extra homes per 100 lot acres a year, × 299.01). 35 of 10,000 fake
  sets were as big as the real result. Not widened, because it comes from fake-law estimates. The post hoc set 3 is not
  in the tool.
  - History: 2026-12-08 to 2026-12-14, 4,184 to 16,288 around a central of 10,028 (11 of 10,000 fake sets as big); before
    2026-12-08, 3,922 to 16,335, a place bootstrap widened ×1.1827 ([FAKE_STOPS_PLAN.md](FAKE_STOPS_PLAN.md)).
- **Size of the effect (AQ-071).** Extra homes near stops over 2027–2031, Wisconsin (`reference/tod_optiond_line.csv`, its central row from `reference/tod_run_2026-12-11_headline.csv` since 2026-12-14; ranges = each place left out in turn):
  - **Lower: the rezoned parcels' own gain only, 3,958 (90% range 2,280 to 5,791; leave one place out 1,600 to 4,873)** (AQ-072). From the 2026-12-07 data, before R1 to R4 and the Austin swap: the edge test (`scripts/run_tod_causal_edge.py`) reads the lot tables without the study-set run's counted-path steps, so it was not rerun. The edge test: lots just inside a district boundary against lots just outside (91 m), after minus before, in the 5 places whose two sides were alike before the reform (Philadelphia, Austin, Chicago 2015, Denver, Saint Paul), pooled 88.2 extra homes per 100 lot acres a year of district land × 15% × 4,874 lot acres ÷ 100 × 5 years × 1.227. It counts only the rezoned lots' own gain, so it is a floor; fake boundaries show about zero, and broad upzonings show no jump ([CAUSAL_FRAMEWORK_PLAN.md](CAUSAL_FRAMEWORK_PLAN.md), Test 2 and its expansion).
  - **Central: the average district place, across about 12% of lots within ¼ mile of transit, 10,230 (range 7,545 to 12,232, each place left out; Seattle's two rezonings left out together).** The places' mean effect within ¼ mile, 34.21 extra homes per 100 lot acres a year (study-set run of 2026-12-11, set 1) × 4,874 lot acres within ¼ mile of rail and rapid stops (Milwaukee and Madison) × 5 years × 1.227 for the rest of the state. Until 2026-12-14: 10,028 (33.54; range 7,580 to 12,010). The upper line and the district-size what-ifs use set 1 by the same formula (below); the lower line (edge test, from the 2026-12-07 data, before R1 to R4 and the Austin swap) and the 2×2 what-ifs come from other tests that the run did not redo, and stay as before.
  - **Land scale updated 2026-12-14** (owner Ryan; [STATEWIDE_LAND_SCALE_PLAN_2026-12-14.md](STATEWIDE_LAND_SCALE_PLAN_2026-12-14.md)). The statewide scale now uses the same lot method as the 4,874 acres: 6,019.6 ÷ 4,874.1 = **1.2350** (was 1.2269, from a different lot method). Every line and what-if that uses it rises by 1.2350 ÷ 1.2269 (0.66%): central 10,298 (was 10,230); range 3,855 to 16,855 (was 3,830 to 16,745); leave one place out 7,595 to 12,313; upper 12,798 (was 12,714); lower 3,984 (was 3,958, still 2026-12-07 data). Placement across places now uses the same new land table. Figures elsewhere in this file are from before this update.
  - **Rail main line, 2026-12-14** (owner Ryan, 22:07 UTC: "Let's do A in the scenario and a sensitivity for B if we added those routes with the same uptake as rail"; [RAIL_MAIN_LINE_PLAN_2026-12-14.md](RAIL_MAIN_LINE_PLAN_2026-12-14.md); AQ-083). The law's qualifying stations are rail, streetcar and commuter rail only (The Hop, the Kenosha streetcar, Metra's Kenosha station; commuter rail counted at the rail rate), ¼ mile everywhere: land, lines, placement, the near-stop baseline and the station-area homes. Bus rapid transit (Route A, CONNECT 1) does not qualify. Statewide ¼-mile lot acres 770.2 (Milwaukee 520.1, Kenosha 249.2); central 1,318 (range 493 to 2,157; leave one place out 972 to 1,576); lower 510; upper 1,638. Placement: Milwaukee 67.6%, Kenosha 32.4%, Madison 0. Station-area homes 12,924 (was 313,627 on the former definition); near-stop current-law baseline 61 over Years 1–5 (was 11,527). Sensitivity B (labelled; post hoc, chosen after the numbers were seen; effect measured at rail stations, applied to bus rapid transit): Route A and CONNECT 1 served-by stops added, 82 stations, 5,693.1 acres, about 9,739 (3,646 to 15,941).
  - **Stops located in Wisconsin, 2026-12-14** (owner Ryan: "use the national transit data for identifying stops geographically located in WI"). The stop layer is every NTM boarding stop inside Wisconsin, whatever the agency's home state; rail and rapid by the same rule. It adds Metra's Kenosha station (rail) and Duluth Transit's Superior bus stops (not rapid). Stations stay 104; statewide acres 6,022.2; s = 1.2356; central 10,302; range 3,857 to 16,863; upper 12,804; lower 3,986. Amtrak stays excluded; "with Amtrak" is not computed (its stations are a separate NTAD layer, not fetched).
  - **Statewide scale (owner 2026-11-02 14:54, "You can switch.").** All Wisconsin lot acres within ¼ mile of rail and rapid stops ÷ those in the cities of Milwaukee and Madison: 6,394 ÷ 5,212 = 1.227, computed from `reference/tod_station_areas.csv` (the same land the placement uses). It replaced homes within ½ mile, 89,528 ÷ 80,930 = 1.106.
  - **Upper: the average district place, scaled up to 15% of lots within ¼ mile of transit, 12,714 (leave one place out 9,004 to 16,985; 12,521 until 2026-12-14)** (AQ-075; the option D upper of AQ-071). The 11 places' pooled effect per share of land zoned × 15% (set 1's place effects and lot shares since 2026-12-14, `reference/tod_run_2026-12-11_place_effects.csv` and `_lot_vs_acre_share.csv`): 42.5 extra homes (41.9 before) per 100 lot acres a year within ¼ mile, × the same acres, years and scale (`reference/tod_optiond_line.csv` row `optiond_average_scaled_15`, copied to `reference/tod_causal_lines.csv` row `upper_average_scaled_15`). Caveat: among the 11 places the effect fell as the district share grew (rank correlation −0.32; a straight line at 15% gives 8,353), so scaling up leans on the smallest districts. Owner: "good catch - yes to all three", 2026-11-03 11:52.
  - **The 2×2 readings, now what-ifs (AQ-075).** Upzoning with new transit lines (T2b; the upper under AQ-072): near lines 0–3 years old at the reform, rezoned stops gained 44.99 extra homes per 100 lot acres a year more than new-line stops not rezoned: 13,451 (leave one place out 10,431 to 15,049). Its before-reform check (T2b-PT) failed: rezoned stops on new lines were already gaining 30.2 per 100 lot acres a year before any reform (90% 12.0 to 50.7). Upzoning with new transit lines, minus the growth already under way before the reforms (fake-years check): 18.8 per 100 lot acres a year, 5,624 homes (paired place bootstrap 90% −2,776 to 13,666; leave one place out 2,340 to 9,684), read from `reference/tod_causal_line_age_pretrend.csv`.
  - **Beside the central:** line-age matched 893 (90% 350 to 1,822; a labelled check on How sure, because some opening years are coded from agency pages); Massachusetts MBTA Communities, first year: no rise; Los Angeles TOC tier cutoffs: a bigger bonus did not add building. Transit alone (new lines, no rezoning): +17.8 per 100 lot acres a year, about 5,315 homes, which belongs in the baseline, not the law.
  - Former option D lower (AQ-071), now a what-if: 824 (best lot model, −90 to 1,006). The option D upper (12,714) is the upper line again (AQ-075).
  - Former lines (broader law), now what-ifs: strong 17,148 (Auckland). The former central (average reform city at 71% coverage, AQ-070), the former little (station-area model, AQ-069) and the drift rule (AQ-068) were dropped on 2026-12-14: they used the team-coded zoning tables.
  - **Labels (owner 2026-11-02 22:29):** "approve the TOD lines. I think Central should say (average, across 12% of lots within .25 miles of transit) and Upper should say (scaled to 15% of lots within .25 miles of transit)". The tool now reads "Central: the average district place, across about 12% of lots within ¼ mile of transit" and "Upper: the average district place, scaled up to 15% of lots within ¼ mile of transit".
  - **Data fixes behind these lines (2026-11-02).** Lot land counted once; missing lot sizes filled from each city's own Census land share; New York hotel, condo-hotel, care-home and superseded-job rule rows and Philadelphia double counts removed (3,929 rule rows plus 45 hand rows); Seattle corrections. Before the fixes the lines were 499 / 9,822 / 12,264.
- **Where homes land (AQ-071).** Each place's share of the statewide total = its share of the lot acres within ¼ mile of rail and rapid stops (central: Madison 5,721, Milwaukee 2,453, Wauwatosa 964, Kenosha 416, Shorewood Hills 252, Sun Prairie 145, Burke 73, Blooming Grove 4). The former placement by the old law's added floor area (AQ-051) was dropped on 2026-12-14: it used the team-coded zoning tables.
- **No floor at zero.** Places already at or above the law get no addition, but a measured line may be below zero where the evidence says so (owner rule against evidence-free floors).
- **Timing (AQ-080, owner 2026-11-11 00:07).**
  - Every line, and the range's two ends, follow the yearly build-up measured across the same 11 district places behind the range: their average effect in each of the first five years after reform, each place weighted equally (`reference/tod_first_year_check.csv`, rows "by year (place-equal weight)", from `scripts/run_tod_first_year_check.py`).
  - Measured effects, extra homes per 100 lot acres a year within ¼ mile: 25.6, −5.2, 85.9, 42.3 and 19.1 in years 1 to 5. As shares of their five-year sum: 15.3%, −3.1%, 51.2%, 25.2% and 11.4% for 2027–2031.
  - Year 2 (2028) is slightly negative and is used as measured (no zero floor). The script reads the shares from the CSV (`eleven_place_build_up()` in `scripts/run_tod_model.py`).
  - Only the yearly split changed then (2026-11-11); the five-year totals did not.
  - **Since 2026-12-15 (owner, "yeah run that")** the yearly split is a smoothed S-shaped (logistic) build-up instead: 2.5%, 12.4%, 36.7%, 36.3% and 12.1% of the five-year total in Years 1–5. It won a leave-one-place-out test. Label: chosen after the measured ramp was seen; the win depends on 3 of 10 places ([SMOOTH_RAMP_PLAN_2026-12-15.md](SMOOTH_RAMP_PLAN_2026-12-15.md)). Timing only: the five-year totals did not change.
  - Central line (10,230, since 2026-12-14) by year, 2027–2031: 1,560, −319, 5,241, 2,583, 1,164. Range low end: 584, −119, 1,962, 967, 436. Range high end: 2,554, −522, 8,579, 4,228, 1,905.
  - Before AQ-080 the lines followed the build-up after 17 New York City rezonings in 2003–2013 (shares 9.8%, 9.3%, 26.4%, 47.9%, 6.6%). It is kept as the What-if "Timing: New York rezonings' build-up (the former ramp)", beside the existing smoothed-2031 what-if.
  - The former strong line (Auckland) keeps Auckland's own yearly pattern in its what-if.

## 3. Data sources and cleaning steps

All data are fetched by script, with the source, date, size and checksum recorded. Raw files are not committed ([DATA_PROVENANCE.md](../DATA_PROVENANCE.md)).

- **Transit stops and routes:** the U.S. DOT National Transit Map (BTS, compiled 23 September 2026; 27 Wisconsin agencies, 13,052 stops).
  - Route frequency comes from 16 agencies' own GTFS schedules. Milwaukee's official file timed out, so a May 2025 copy from the Mobility Database is used.
  - Madison's frequency comes from its route descriptions in the National Transit Map. Madison Metro's own file is not used while its licence is an open question for office hours (AQ-045).
  - Amtrak stations come from the BTS Amtrak Stations layer.
- **Homes near stops:** 2020 census blocks (housing units), with a block counted when its internal point lies within the distance.
- **Land:**
  - Wisconsin statewide parcels (V12) for the six counties with qualifying stops.
  - Existing homes: Milwaukee's property file and Madison's assessor data.
  - Homes are placed by lot acres within ¼ mile of rail and rapid stops. That needs no zoning rules.
- **No coded zoning (owner, 2026-12-14: "TOD can drop them").**
  - The team-coded zoning tables (`reference/tod_zoning_rules_milwaukee.csv`, `reference/tod_zoning_rules_madison.csv`) were not fetched by script.
  - The tool no longer uses them. They stay in the repository, unused by `scripts/run_tod_model.py` and `scripts/build_tod_bundle.py`.
  - Dropped with them: the 0.719 suburb scaling (coded ÷ estimated capacity), the per-acre sizing, the Madison test card, the Madison share check, the old-law placement what-if and three earlier-method what-ifs.
  - No headline number changed: the counted lines use only lot land area.
- **Floor area per home:** measured from permits for new buildings of 5 or more homes, 2018–2025:
  - Madison: 1,512 sq ft;
  - Milwaukee: 1,192 sq ft;
  - pooled: 1,467 sq ft.
- **Baseline:** the shared all-housing baseline (Census Building Permits Survey, with Milwaukee's apartments taken from the city's property file, AQ-048). Each place's baseline is split by its share of homes near stops.
- **Comparison cases:** city permit files with unit counts and dates, matched to parcels and zoning before and after the reform.
  - Cases: Charlotte, New York (Park Slope, Downtown Brooklyn and 17 rezonings pooled), Philadelphia, Chicago, Saint Paul and Madison.
  - Cleaning: duplicate and staged permits are removed, and the per-year counts are checked against the Census survey.
  - Not-homes code list (rule R1): a big lot's new homes are zeroed when its use code is on its place's list (hotels, dorms, care homes).
    - Chicago, Charlotte and Salt Lake City have no not-homes code list (rule R1), so any hotel, dorm or care-home records there stay counted.
    - Chicago's Cook County codes were removed because their only source refuses scripts (the Assessor's class definitions, HTTP 403).
    - Removing them changed no number: no listed Chicago lot within ¼ mile had 100 or more new homes (`docs/tod/SCRIPTED_ONLY_RERUN_PLAN_2026-12-14.md` on branch `tod-scripted-check`).
  - Privacy: no parcel or permit numbers are committed.
- **Reform dates:** `reference/tod_reform_dates.csv` gives each of the 11 places' reform year, which date it is (passage, adoption or effective), and its source.
  - Every row cites the ordinance or council record. Four also cite published research.
  - New York, Philadelphia and Denver dates are read by script from the cities' own zoning layers.
  - A test checks that the years in the code match the table.
  - Full notes: `docs/tod/TOD_LAW_DATES_SOURCES.md`.

## 4. Methodological approach

1. **Policy research.** Ten state laws were classified against the benchmark from their statute text. None fully meets it; California SB 79, Washington HB 1491, British Columbia Bill 47 and Massachusetts's MBTA Communities law come nearest. 58 city upzonings were inventoried.
2. **Comparison cases, against a plan written beforehand** ([CASE_ANALYSIS_PLAN.md](CASE_ANALYSIS_PLAN.md)).
   - Method: difference-in-differences of homes permitted per eligible acre per year, comparing lots whose allowed density rose with lots whose zoning did not change.
   - Results, in extra homes per acre per year for each 1.0 of added floor area ratio:
     - Park Slope 2.93;
     - Downtown Brooklyn 2.20;
     - the New York pooled set 0.67;
     - Chicago, held out, 0.24.
   - Charlotte and Philadelphia are small or have no floor-area measure.
3. **Earlier checks, dropped (2026-12-14).** The held-out Madison test of the per-acre method ([MADISON_TEST_PREREG.md](MADISON_TEST_PREREG.md)) and the per-acre scale check both used the team-coded zoning tables. They are no longer in the tool. Their records stay in [MADISON_TEST_RESULTS.md](MADISON_TEST_RESULTS.md) and [MODEL.md](MODEL.md).
4. **Why per-acre rates were set aside.** A block-level gain partly moves building from neighbouring blocks, so per-acre rates overstate a city's net gain.
5. **Sizing.** Since AQ-071 the statewide total comes from the 11 district places' measured station-area effects (section 2), and homes are placed across places in proportion to lot acres within ¼ mile of rail and rapid stops. The per-acre response from the cases above no longer sizes or places the line.
6. **Aggregation.** Station areas add up to municipalities, counties, Assembly and Senate districts, and the state.

## 5. Limitations and known edge cases

- **No Wisconsin test of the adopted sizing.** The Madison test checked the earlier per-acre method. It used the team-coded zoning tables and is no longer shown.
- **Chosen land versus a mandate.** The 11 places chose their district land, often land builders already wanted (old industrial land, low-value lots). A state mandate makes every city act, on land it may pick less well, so it may do less; the random placement does not capture this. Near Milwaukee's new streetcar, building rose by a similar amount with no rezoning, so part of the measured gain may come from new transit or booming neighbourhoods.
- **District size.** The places averaged 12% districts; the law asks for 15%. The upper line (12,714) assumes the effect grows in proportion; the central does not scale it.
- **No model beat the average.** Lot, stop-level, place, tract and affordability-rule models were all tried (OPTION_D_PLAN.md log); none beat the plain average on hidden places, so the lines carry no Wisconsin-specific trait adjustment.
- **Districts, not citywide upzoning.** For the 5 broad upzonings left out of training (BelRed, Honolulu, Los Angeles TOC, San Diego, Chicago 2022; measured −13.3 to +29.4 extra homes per 100 lot acres a year within ¼ mile), the average rule predicts +33.5 for each (median miss 42.9), the scaled rule 139 to 279 (median miss 240), and zero misses by a median 10.6 (`reference/tod_optiond_broad_check.csv`). The lines describe districts, not citywide upzoning.
- **Record years.** The lower line takes the Madison metro's apartment permitting above its own record year in 2030; the central and the upper in 2029–2030 (Madison) and 2030 (Milwaukee). No line passes the highest peer-metro year. The compare screen says so beside the lines.
- **Baseline and new-line growth.** The near-stop baseline (11,525 on shared baseline v6, since 2026-12-14; 15,343 on v5; 14,654 on v4) spreads each place's 2023–2025 permits by its share of homes near stops; it includes years after The Hop and most of CONNECT 1's first year but not Rapid Route A, and does not concentrate growth near the new stops. Its ¼-mile part was about 4,250 over five years on v4, against about 5,315 for transit-alone growth; in Milwaukee recent building within ¼ mile (about 200 homes a year in new 5+ unit buildings, 2018–2025) is about twice the baseline's ¼-mile share (about 94 a year). So current law near stops may be understated; the law's lines exclude transit-alone growth (AQ-072).
- **Madison's 2023 overlay** already allows more along much of Rapid Route A; the model does not credit it, so Madison's share may be overstated.
- **Former typical line (Stacy et al. 2023, now a what-if).** Only 28 of Stacy et al.'s 96 loosening reforms changed floor area, density or height; a 2025–2026 AEI Housing Center review found most of its 180 reforms minor, misplaced or misclassified ([research/STACY_AEI_REVIEW.md](research/STACY_AEI_REVIEW.md), AQ-059).
- **Why places differ.** A pre-registered effect-heterogeneity analysis tested 12 local traits (such as home values, incomes, rents, lot sizes, existing density and distance to downtown) on rezonings and station areas in six cities, using leave-one-city-out cross-validation. Eight methods were tried: weighted regression, LASSO, a regression tree, a random forest, gradient boosting, a causal forest, nearest neighbours and a multilevel model. All 66 pairs of traits were also tested. None predicted where upzoning added more homes better than a plain average, so the scenarios stay wide ([TRAITS_RESULTS.md](TRAITS_RESULTS.md)). A second test entered 91 census variables (housing, incomes, commuting, car ownership and more) for 8 cities; again nothing beat the plain average ([ALLVARS_RESULTS.md](ALLVARS_RESULTS.md)).
- **Checks against our own cities.** In 8 US cities that upzoned land near transit, the extra homes permitted over five years, net of building moved within the city, came to 0.04% (Los Angeles) to 1.24% (Madison) of the city's homes. Saint Paul, with one year of data before its reform, was −0.12%. In no city did building fall next to the upzoned area ([NET_EFFECT_RESULTS.md](NET_EFFECT_RESULTS.md)). A comparison of six of these cities with 10 matched US cities that made no such reform agreed in 5 of 6. But it can only detect changes of about 4% to 5% of a city's homes over five years, so it cannot narrow the range ([CONTROL_CITIES_RESULTS.md](CONTROL_CITIES_RESULTS.md)).
- **TOD alone versus TOD with parking reform.** The cases cannot separate the two. The measured effect is rezoning together with parking relief, which is why the modelled district has no parking minimums.
- **Concentration.** Almost all extra homes land in Milwaukee County and Dane County.
- **Edge cases:**
  - Places with few homes but eligible vacant or commercial land, such as River Hills, get additions.
  - Wauwatosa's Census permit counts are low, which may be an under-count like Milwaukee's.
- **Data gaps:**
  - Green Bay has no current schedule, so none of its routes counts as frequent.
  - Superior and Metra's Kenosha station are missing.
  - Milwaukee's schedule is from 2025.
- **Not modelled:** rents, displacement, transit ridership and completions.
- **Open item:** Wire run_tod_causal_edge.py to the counted path after the deadline, if Ryan wants the lower line updated.

## 6. Sensitivity notes (extra homes 2027–2031, central unless stated)

- **The law's addition:**
  - Lower at the ends of its range: 2,280 to 5,791 (90%). Central: 7,545 to 12,232 (each place left out). Upper: 9,004 to 16,985 (each place left out).
  - Upzoning with new transit lines (the 2×2): 1,732; minus the growth already under way before the reforms: 724 (AQ-075; both labelled checks on How sure since 2026-12-15). Former option D lower 824 (best lot model). Line-age matched: 893 (a labelled check on How sure).
  - District of 10%: 8,476; of 25%: 21,190 (the upper line's method). Straight line through the places at 15%: 8,353. The fitted slope is negative (a = 60.06, b = −214.19, from 11 points), so this line is a what-if, not a model of how district share drives the effect.
  - Former line for the broader law: strong 17,148 (Auckland, its own yearly pattern). Earlier: Los Angeles TOC 171, Stacy et al. 2,509. (The former central, former little and drift rule were dropped on 2026-12-14.)
  - Final year smoothed: same totals, with 2,248 homes in 2031 instead of 664 (central).
- **Where homes land (totals unchanged):**
  - Only Milwaukee and Madison cities get homes: Milwaukee metro 3,010 and Madison metro 7,018.
  - Stop definitions change only current law near stops: rail and rapid only 5,573; 20-minute buses 12,450; all 15-minute stops within ½ mile 14,788 (main 11,525; shared baseline v6, since 2026-12-14; on v5: 6,343, 16,760, 19,528 and main 15,343). The law's addition is the same.
- **Baseline only:** 6,677 to 25,865 (v4 statewide pair applied to this area; aims at 90% for the state total, not tested for this area; the pair is built from all states' past five-year outcomes), or 11,503 with Milwaukee's apartments as the Census published them. The addition is unchanged.

## 7. Intended users and appropriate use cases

- **Intended users:** Wisconsin legislators and staff, and local officials in Milwaukee, Madison and other cities with frequent transit.
- **Good uses:**
  - comparing the likely size of a TOD law with current law;
  - seeing where the extra homes would go;
  - understanding the range of the evidence (the upper line is about 3.2 times the lower one);
  - comparing TOD with ADU and parking reform.
- **Not appropriate for:**
  - parcel-level forecasts;
  - predicting a specific project;
  - setting housing targets;
  - forecasting effects after 2031;
  - judging rents or displacement.

Read the scenarios as different readings of the same 11 district places (best model, plain average, average scaled to 15%), not as a statistical confidence interval.
