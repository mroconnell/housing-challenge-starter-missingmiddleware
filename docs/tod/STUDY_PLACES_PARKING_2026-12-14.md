# Study places: parking minimums and heights at the rezoning (2026-12-14)

The question: did each studied rezoning (set 1, 11 places) cut or remove parking minimums in its district at the same time, or within its 5-year after window? This decides the parking wording of the Wisconsin benchmark law.

- This is research for the model, not legal advice.
- All pages were read on 2026-12-14. Nothing was downloaded as a dataset. Some PDFs were fetched only so their text could be read.
- "Same time" means the same ordinance or the same effective date as the rezoning.
- "Window" means the 5 after years the model uses for that place.
- Heights and FAR are for the deck only. They are not model inputs.

## Corrections to `reference/tod_cases.csv` (not yet applied)

- **Portland:** the row is `portland_central_city_2035`, which is the wrong reform. The study place is Better Housing by Design (Ordinance 189805, effective 2020-03-01). That reform has no row yet.
- **Seattle Othello and Mount Baker:** the rows say "unknown". The city's directors' reports show that neither rezone changed parking. Station area overlays and urban villages near frequent transit already had no residential minimum.
- **Austin:** the row says "Reduced (detail unknown)". The station regulating plans set the minimum at 60% of the citywide standard (a 40% cut).
- **Philadelphia:** the row says "code-wide unchanged". In fact the 2012 code cut multifamily minimums citywide, before any of the 83 rezonings (2013–2019). Some districts went lower again later.
- **Chicago:** the 2015 detail is confirmed from the ordinance text.

## Table

Abbreviations:
- **min.** = parking minimum (spaces a builder must provide).
- **FAR** = floor area ratio (building floor area ÷ lot area).
- **SAOD** = Seattle's Station Area Overlay District.
- **TN** = Saint Paul's Traditional Neighborhood zones.

| Place | Rezoning (model year) | Min. cut or removed at the same time? | What changed in parking | Date, and where it applied | Height before → after (FAR where the code uses it) | Sources (read 2026-12-14) |
|---|---|---|---|---|---|---|
| Philadelphia (83 rezonings pooled) | Remappings under the 2012 code, 2013–2019 | **No** at the rezonings themselves. Citywide cuts came before them, and again within most windows. | 2012 code: multifamily min. cut from 1 space per unit (old code) to 3 per 10 units. 0 for 9 or fewer units in RM-1 and CMX-2. Current code: 0 in RM-1, CMX-2/2.5 and CMX-4/5; 3 per 10 units in CMX-3. The later cut came from Bills 210075 / 210078-A (2021) or 250525 (2025); which one was not checked. | Citywide, 2012-08-22, before every rezoning. Later amendment 2021 (inside the 2014–2019 rezonings' windows) or 2025. | Typical: RSA-5 → RM-1 / CMX-2, about 38 ft before and after. Most rezonings added homes allowed, not height. Range up to CMX-2.5 (55 ft) and CMX-3/4 (FAR-based). **Unverified** (district heights from memory of the code, not per rezoning). | [Phila. Code §14-802](https://codelibrary.amlegal.com/codes/philadelphia/latest/philadelphia_pa/0-0-0-293733); [Bill 160710 text (shows the 2012–2016 table)](https://city-council.org/files/160710); [CNU on the 2012 code](https://cnu.org/node/1038) |
| Chicago 2015 | TOD ordinance expansion, SO2015-5334 | **Yes** | Residential min. may be cut up to 50% by right. Up to 100% with a special use, a Type I rezoning or a planned development. Applies in B, C and D districts within 1,320 ft of a CTA or Metra station, or 2,640 ft on pedestrian streets. Before (2013 ordinance): 600 / 1,200 ft. | Near stations generally (citywide rule), effective 2015-11-01. Same ordinance as the FAR and height bonus. | B3-3 / C-3 lots: FAR 3.0 → 3.5, and up to 4.0 with on-site affordable units. Height → 50–75 ft depending on lot width (80 ft with affordable units). Only through a Type I rezoning or planned development. | [SO2015-5334 (City Clerk tracking sheet and text)](https://metroplanning.org/wp-content/uploads/2024/01/so2015-5334.pdf); [TOD ordinance as revised 9-24-15](https://www.44thward.org/wp-content/uploads/2018/06/Transit-Oriented-Development-TOD-Ordinance-revised-9-24-15.pdf) |
| Seattle Mount Baker 2014 | North Rainier / Mount Baker rezone (Ord. 124513) | **No.** Already none before. | The rezone changed street-level parking placement only. Residential uses in the SAOD and in urban villages near frequent transit already had no min. | Rule applies near stations generally. It existed before the rezone (by the 2011–12 regulatory reform at the latest). | NC3-65 / C1-65 / NC3P-65 → SM-85 on most parcels. SM-125 on 2 large parcels; SM-65 on 1 area. | [DPD directors' report, 2013-06-14](https://seattle.gov/Documents/Departments/OPCD/OngoingInitiatives/NorthRainier/DPDNorthRainierRezoneDirectorsReport.pdf); [DPD parking changes summary](https://seattle.gov/Documents/Departments/OPCD/Vault/RegulatoryReform/ParkingChangesSummary.pdf); [SDCI parking review 2015](https://seattle.gov/Documents/Departments/HALA/Track/Parking_Review_SDCI_April2015.pdf) |
| Seattle Othello 2012 | Othello and North Beacon Hill rezones (CB 117412, CB 117375) | **No** by the rezone. The date the "no minimum" rule started is not pinned down. | The rezone did not touch parking. SAOD residential: no min. where transit is frequent. That rule was either already in place or added by the 2011–12 citywide reform, which falls in the same window. | Near stations generally. Not specific to Othello. | Othello: NC3-65 → NC3P-85; NC3P 65 → 85 ft; LR2/LR3 → NC3-65 / NC3P-85; SF 5000 → C1-40. N. Beacon Hill: 40 → 65 ft. | [Othello directors' report, 2011-10-12 draft](https://www.seattle.gov/Documents/Departments/OPCD/Vault/Othello/OthelloRezoneDirectorsReport.pdf); [N. Beacon Hill directors' report, 2011-10-28](https://seattle.gov/Documents/Departments/OPCD/Vault/NorthBeaconHillNeighborhoodPlanUpdate/NorthBeaconRezoneDirectorsReport.pdf); [DPD parking changes summary](https://seattle.gov/Documents/Departments/OPCD/Vault/RegulatoryReform/ParkingChangesSummary.pdf); [Council post 2012-05-10](https://council.seattle.gov/2012/05/10/removing-minimum-parking-requirements-where-unneeded/) |
| Denver 2018 | 38th & Blake: DO-7 design overlay and IO-1 incentive overlay | **Yes** | "All uses" inside DO-7 and within ½ mile of the 38th & Blake platform are exempt from the minimum vehicle parking (DZC 9.4.5.11.H). | Reform district, same ordinance. Council vote 2018-02-12. | Base height stays with the underlying zone (about 5–8 stories). With affordable units in IO-1: up to 8–16 stories. **Before heights not checked per lot.** | [DZC RiNo overlays, council redline 2018-01-11](https://www.denvergov.org/content/dam/denvergov/Portals/646/documents/Zoning/text_amendments/38_Blake/DZC_RiNo_Overlays_Amendment_Council_Redline_01-11-18.pdf); [BHFS summary](https://www.bhfs.com/Templates/media/files/Denver%20City%20Council%20Approves%20Zoning%20Amendments%20Permitting%20Construction%20Up%20to%2016%20Stories%20in%20RiNo.pdf) |
| New York (23 rezonings pooled) | Neighborhood upzonings 2003–2013 | **No** for most. | Minimums were kept. Typical after: parking for 50% of units in R6A / R7A, against 70% (or 50% under Quality Housing) in the old R6. Downtown Brooklyn's min. was halved (40% → 20% of units) on 2012-12-10, 8 years after its 2004 rezoning, so outside its window. ZQA (2016-03-22) made parking optional only for affordable and senior housing in the Transit Zone; market-rate minimums stayed. ZQA falls in the window only for the 2011 and 2013 rezonings (2 of 23). | Rezoning districts kept their minimums. Later changes were citywide or for one area. | Before: mean FAR 1.375 on upzoned parcels (Liao, Table 3). Often R6 (no fixed height limit, sky exposure plane) or lower. After, typical: R6A 70 ft / FAR 3.0; R7A 80 ft / FAR 3.45 (4.6 with affordable units); range R6B 50 ft (FAR 2.0) to R8A about 120 ft (R8A **unverified**). | [DCP Greenpoint-Williamsburg contextual rezoning](https://www.nyc.gov/assets/planning/download/pdf/plans/greenpoint-williamsburg-contextual/greenpointwill_con.pdf); [DCP Sunset Park rezoning](https://www.nyc.gov/assets/planning/download/pdf/plans/sunset-park/sunset_park.pdf); [DCP Downtown Brooklyn parking text](https://www.nyc.gov/assets/planning/download/pdf/plans/downtown-brooklyn-parking/dwn_bk_ped_park.pdf); [DCP ZQA](https://www.nyc.gov/site/planning/plans/zqa/zoning-for-quality-and-affordability.page) |
| Salt Lake City 2010 | TSA district, Ord. 59 of 2010 | **Yes** | Core area: no min. Transition area: min. is 50% of the standard. Maximums of 1 space per unit (core) and 1.5 (transition). | Reform district, same ordinance (amended 21A.44.040.C.8). Passed 2010-08-10, effective 2010-08-11. | Core 75–90 ft, transition 50–60 ft, no density cap (repo, coded "observed"). **Before: not recorded.** | [Ordinance 59 of 2010](https://www.slcinfobase.com/Ord_by_Chron_2010-2019/Documents/ordinance59of2010.htm); [Planning Commission staff report 2010-05-12](http://www.slcdocs.com/Planning/Planning%20Commission/2010/May/00096.pdf) |
| Saint Paul 2011 | Central Corridor Zoning Study (T3 / T4 rezonings) | **Yes** | TN zones within ¼ mile of University Ave stations: no min. (Sec. 63.207(b)). Residential min. cut 25% in T3 and T4. The 2008 interim overlay had already set no residential min. and a maximum of 1 per unit. | Reform corridor, same study. 2011 (the exact effective date is still open in the repo). | Before: mostly B and I zones (heights not recorded). After: T3 45–55 ft, FAR 0.5–3.0; T4 75 ft, no FAR cap. | [Metro Council case study](https://metrocouncil.org/Communities/Planning/TOD/Files/Case-Study-St-Paul-Central-Corridor-Zoning.aspx); [Planning Commission cover memo (committee recommendation)](https://www.stpaul.gov/DocumentCenter/Government/Planning%20&%20Economic%20Development/Planning/Green%20Line/Planning%20Commission%20cover%20memo.PDF); [Interim overlay §67.707](https://www.stpaul.gov/DocumentCenter/Government/Planning%20&%20Economic%20Development/Planning/Green%20Line/Overlay%20District%20Requirements%2011-17-10.pdf) |
| Charlotte 2019 | TOD text amendment 2018-169 and alignment rezoning 2019-102 | **Yes** | "No vehicle parking is required for any use in any TOD District", except bars and restaurants near single-family zones (§15.5.2.A). Residential maximums: 0.9 per bedroom (UC), 1.0 (CC), 1.1 (NC, TR). | Reform districts. Text adopted 2019-04-15; map 2019-11-18. The before zones (mostly business and industrial) had standard minimums. | About 40 ft before (repo; **source_lead**). After, by right: TOD-UC 130 ft, TOD-CC 90 ft, TOD-NC 75 ft, TOD-TR 50 ft. Bonus up to 300 ft in UC. No FAR. | [Approved TOD regulations, 2018-169](https://ww.charmeck.org/Planning/Rezoning/2018/153-169/2018-169%20Approved%20Transit%20Oriented%20Development%20Regulations.pdf) |
| Portland 2020 | Better Housing by Design, Ord. 189805 (not Central City 2035) | **Partial** | Sites of 10,000 sq ft or less in RM1–RM4: no min. (0 for up to 30 units, then 0.20–0.33 per unit). Larger sites: Standard A. The near-transit rule (0 for up to 30 units within 1,500 ft of a station or 500 ft of a frequent bus line) already existed. Later in the window: minimums removed near transit (2022-12-31), then citywide (Ord. 191310, 2023-06-30). | Reform zones, same date (2020-03-01). Citywide removal inside the window. | Heights mostly unchanged: R3 / R2 (35 / 40 ft) → RM1 35 ft; R1 45 → RM2 45 ft; RH → RM3 65 ft or RM4 75 / 100 ft. Unit-per-site caps were replaced by FAR: RM1 1.0, RM2 1.5, RM3 2.0, RM4 3.0–4.0. | [Title 33.266 as of 2020-03-01](https://www.portland.gov/sites/default/files/2020-09/266-parking-53320.pdf); [BHD adoption news, 2019-12-19](https://www.portland.gov/bps/planning/news/2019/12/19/city-council-votes-adopt-better-housing-design); [BHD zone summary](https://efiles.portlandoregon.gov/record/13435142/file/document); [PHB memo 2023-03-28](https://www.portland.gov/phb/documents/ih-calibration-study-work-group-meeting-6bps-ih-zoning-bonus-updated/download); [Ord. 191310](https://www.portland.gov/council/documents/ordinance/passed/191310) |
| Austin 2009 | Station regulating plans: Plaza Saltillo, MLK, Lamar/Justin (effective 2009-03) | **Partial** | Min. is 60% of LDC Appendix A (a 40% cut). Maximum 100% (110% if the extra spaces are public). Further reductions are allowed, but never below 50% of Appendix A. | Reform districts. Same plans (Ord. 20081211-086, effective 2009-03-01; MLK 2009-03-23). | Before: varied, not recorded. After: base 40–60 ft. The MLK bonus allows a total of 60 ft; Saltillo's total maximum is 60 ft. The repo's "bonus to about 85 ft" is **not** supported by these pages. MLK FAR limit is waived with the bonus. | [MLK regulating plan](https://services.austintexas.gov/edims/document.cfm?id=127080); [Lamar/Justin ordinance and plan](https://services.austintexas.gov/edims/document.cfm?id=125533); [First-reading report](https://services.austintexas.gov/edims/document.cfm?id=122327) |

## Count

| Outcome | Places | Count (of 11) |
|---|---|---|
| Minimums cut or removed in the district at the same time (yes) | Chicago, Denver, Salt Lake City, Saint Paul, Charlotte | 5 |
| Partly cut at the same time | Austin (40% cut), Portland (small sites only) | 2 |
| No change at the rezoning; minimums already absent near stations | Seattle Mount Baker, Seattle Othello | 2 |
| No change at the rezoning; minimums kept (or already lowered citywide earlier) | New York, Philadelphia | 2 |

- **Cut in the district at the same time:** 7 of 11 places (5 full, 2 partial).
- **Removed outright by right:** 4 of 11 (Salt Lake City core, Saint Paul ¼ mile, Charlotte, Denver). Chicago allows full removal only with an approval.
- **No residential minimum near stations after the reform:** 6 of 11 (those 4 plus the 2 Seattle places).
- **Minimum still above zero after the reform:** New York (about 50% of units) and Philadelphia's CMX-3 districts. Austin (60% of the standard) and large Portland sites also kept a reduced minimum at first.
- **Within the 5-year window (citywide):** Portland removed minimums entirely. Philadelphia lowered them again only if the 2021 bills did it. New York removed them only for affordable housing, in 2 of 23 rezonings.

## Typical rules after the reform (deck only)

One by-right height per place, near stations. Judgement values are marked.

| Place | Height used (ft) | Note |
|---|---|---|
| Philadelphia | 38 | RM-1 / CMX-2; unverified |
| Portland | 45 | RM2; zones range 35–75 |
| Saint Paul | 55 | T3 top; T4 is 75 |
| Austin | 60 | |
| Chicago | 75 | Dash-3 TOD, wide lots; only via Type I rezoning |
| New York | 80 | R7A |
| Seattle Othello | 85 | |
| Seattle Mount Baker | 85 | |
| Salt Lake City | about 85 | Core 75–90 |
| Denver | about 110 | 8 stories base |
| Charlotte | 130 | TOD-UC |

- **Median new height:** 80 ft, about 6–7 stories (range 38–130 ft).
- **Median FAR:** about 3.2. Only 4 places set a FAR: New York R7A 3.45, Chicago 3.5, Saint Paul T3 up to 3.0, Portland RM2 1.5. The FAR before was about 1.4 in New York and 3.0 in Chicago.
- **Suggested benchmark line:** "allows buildings of about 6–7 stories (about 80 ft) by right within ½ mile of stops, with no unit-count cap".
- Charlotte, Denver and Salt Lake City are above that line. Philadelphia, Portland and Saint Paul are below it.

## What this means for the benchmark wording

- **Most studied places cut parking minimums in the rezoned district at the same time.** Of the 11 places, 7 did so (5 fully, 2 partly). 2 more (both Seattle) already had none near stations. Only New York kept substantive minimums through its window.
- **So "parking rules unchanged" matches 2 of the 11 places at most** (New York, and Philadelphia at the rezoning itself).
- **"Rezoning plus reduced parking minimums near stops" matches 7 of 11 as a same-time change, and 9 of 11 as the state after the reform.**
- This is not legal advice.
