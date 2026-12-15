# Model & Assumptions: parking requirement reduction

Written 2026-10-27 by the parking conductor. Status: the parking section for the project's [Model & Assumptions Overview](../MODEL_AND_ASSUMPTIONS.md), which is a shared file. It follows that file's headings, so the coordinator can merge it there.

## Purpose and scope

**The question.** If Wisconsin removed minimum parking requirements for all housing from 1 January 2027, how many more homes would be permitted over 2027–2031 than under current law, how sure are we, and where would they be?

**The outcome.** New housing units authorized by building permits, counted at permit issuance, in all building sizes. The unit is the same as in the ADU scenario.

**The law modelled.** No minimum off-street parking may be required for any housing, statewide. This matches the challenge benchmark ("Reduce or eliminate minimum parking requirements"), read as "eliminate". North Carolina's HB 162 (signed 6 July 2026, in effect 1 January 2027) is the closest real law. It has no permit data yet.

## Core assumptions and their rationale

1. **Developer-provided parking without mandates (the benchmark's required assumption).** We assume developers keep building the parking that renters, buyers and lenders want. A repeal adds homes only where a minimum forced more parking than the market wanted. The evidence:
   - **Buffalo**, after its 2017 citywide repeal (Hess, D. B., and Rehler, J. (2021), "Minus Minimums: Development Response to the Removal of Minimum Parking Requirements in Buffalo (NY)", *Journal of the American Planning Association* 87(3), 396–408, doi:10.1080/01944363.2020.1864225; read in full): 36 major projects provided 79% of the spaces the old minimums required. Mixed-use projects provided 47%. Stand-alone apartment buildings provided 117%, or 1.34 spaces per unit against a minimum of 1.
   - **Seattle, Minneapolis and Champaign:** similar reductions in parking built. These are source leads, not yet checked against the full papers.

   The scenario does not set a parking ratio itself. It uses the permit outcomes of places that repealed, so whatever parking their developers chose is already built into the result. As an illustration, for Wisconsin we assume developers would build about four-fifths of the spaces today's minimums require, and about all of them for stand-alone apartment buildings, as in Buffalo (79% and 117%). The permit numbers do not depend on this illustration.
2. **Evidence from cities and villages, not states.** No state has removed minimums for all housing long enough to measure. The response comes from 76 US places that did, between 2016 and 2024 (expanded from a first set of 24, then 71; on 2026-10-28 three dropped places were rescued, South Bend, Gastonia and Avondale Estates, and two more were found, Maumee and Saranac Lake; [EXPANDED_RESULTS.md](EXPANDED_RESULTS.md), [SALVAGE_RESULTS.md](SALVAGE_RESULTS.md), [PARTIAL_REFORMS_RESULTS.md](PARTIAL_REFORMS_RESULTS.md)):
   - each checked against its ordinance;
   - each compared with similar places in its own state (falling back to its Census division when the state has too few) that kept their minimums.
   A second, independent check agrees. California's AB 2097 removed minimums within ½ mile of major transit stops in 2023. Near transit, permits changed by +0.13 permits per 1,000 existing homes per year against areas ½ to 1½ miles away (90% interval −1.84 to +1.73, 185 jurisdictions); see [COMPARISON_RESULTS.md](COMPARISON_RESULTS.md).
3. **Central case, "No measurable change" (0 added).** In the one to three years after repeal, the repeal places' permit rate changed by −1.15 permits per 1,000 existing homes per year compared with similar places (74 places). The 90% range (5th to 95th percentile of 2,000 resamples) is −3.63 to +1.45 permits per 1,000 existing homes per year. Held-out repeal places are predicted best by no effect (REFORM_MODELS_RESULTS.md), so the central case is 0. The measured average is the low end (below).
3a. **Low end, "Low end of the evidence" (owner, 2026-11-01).** No logical floor at zero. The low end is the measured average of the 74 repeal places against similar places, −1.15 permits per 1,000 existing homes per year (sample corrected 2026-11-05: Canandaigua's town series, Seabrook and Maumee removed; owner OK 23:16 UTC). Applied unfloored to the same 2,668,677 eligible homes, it gives −15,380 permits over 2027–2031 (12.3% below current law, of 125,081; shared baseline v5). This is the same comparison as the high end. It is pulled down mostly by Austin, Minneapolis and San Francisco; the median repeal place is −0.12. Other measured low figures agree:
   - metro neighbours −18,100;
   - traits-adjusted −16,400 to −19,100;
   - regressions without San Francisco −8,100 to −15,400.

   **Where the low end lands (audit, 2026-11-01):** in proportion to each eligible place's current-law permits, not its existing homes, because a reduction cuts what would have been built. It is about 13.1% of each eligible place's baseline, so no place goes below zero, and no floor is applied.
   The combined TOD + parking view carries it in its low pairing (rule (b) passes reductions through, TOD commit 097718a).
4. **Upper case, "High end of the evidence".** +1.47 permits per 1,000 existing homes per year (owner decision, 2026-10-27, option B; placebo fix approved 2026-10-28; 74-place sample from 2026-11-05). It comes from the control-city (placebo) test. 9,185 cities that never repealed were given the real places' repeal years, with at least 20 stand-ins for each real place, drawn from its state, then its Census division, then the nation, at ½–2× population. Their 20,000 set averages run from −2.31 to +2.63 (middle 90%), around a middle of +0.00. Centred on the real average of −1.15, that spread runs from −3.47 to +1.47. This agrees with resampling the 74 places (95th percentile +1.45, 19,328 permits). An earlier version gave big cities only 1 to 4 stand-ins, which gave a lumpy spread and a false lean toward growth; it gave +0.95 (12,695 permits). The first 24 places' +2.21 is kept as a sensitivity. The rate is applied to the 2,668,677 existing Wisconsin homes outside the 9 places that already have no minimums (10 municipality pieces, because Brodhead spans two counties) and the 9 that removed them with conditions (Stage 2, owner OK 2026-11-03). That gives 19,649 permits over 2027–2031, 15.7% above current law (19,649 of 125,081, baseline v5).
   **Shared reporting (AQ-054).** In additional homes permitted per year against the shared all-housing baseline, the central case adds 0 a year and the upper case about 3,930 a year. Home counts that compare reforms use ACS 2020–2024 total housing units: 2,778,572 statewide, of which 2,668,677 are outside the 18 places that already removed minimums (9 fully, 9 with conditions). The median of real cases, applied to Wisconsin, is shown as a reference line: the median repeal place changed by −0.12 permits per 1,000 existing homes per year. Applied to Wisconsin without a floor at zero (owner, 2026-11-03), that is −1,557 permits over 2027–2031 (−311 a year), slightly below the central case.
   **Control-city (placebo) check.** 9,420 cities that kept their minimums were given the real places' repeal years and run through the same calculation, 20,000 times. 21.7% of these placebo studies came out as low as the real places. The real result is ordinary, with no sign that a repeal raised or lowered permits. Their spread sets the upper case ([PLACEBO_RESULTS.md](PLACEBO_RESULTS.md); review in [ASK_WHY_REVIEW.md](ASK_WHY_REVIEW.md)).
   **Near-transit evidence (owner decision, 2026-10-28: reported, not used in the totals).**
   - **What was compared:** reform areas, Seattle's 2012 urban villages and Minneapolis's 2015 near-rail cut (36 areas, census blocks 2000–2020), against 1,040 rail station areas in cities with no parking reform. Each area was measured against the rest of its own city.
   - **Result:** with the same growth before and the same size, reform areas gained +18.8 extra homes per 1,000 existing homes per year (90% range +9.3 to +28.2).
   - **Why it is not used:** Seattle holds 78% of the reform-area homes and had light rail, upzoning and a jobs boom in the same years. Without adjusting for earlier growth, the gap is only +3.9. No model predicted held-out regions.
   - **Effect on the tool:** none. The scenario keeps its range, and this is reported as the strongest evidence that removing parking minimums near rail can add homes.
   - Details: [NEAR_TRANSIT_PLACEBO_RESULTS.md](NEAR_TRANSIT_PLACEBO_RESULTS.md), [NEAR_TRANSIT_PREDICT_RESULTS.md](NEAR_TRANSIT_PREDICT_RESULTS.md), [BLOCK_CATALOG_RESULTS.md](BLOCK_CATALOG_RESULTS.md).
5. **Timing (measured flat).** Each scenario uses its own measured timing (owner, 2026-11-10). For parking the measured timing is flat. Year 1 after repeal can't be told apart from years 2–3: with method 2's mix weights, −0.42 against a −1.44 average over 36 places, and every year's range includes 0 (exploratory check, 2026-11-10). The by-year test found no build-up or fade over up to 9 years (Test 49). So the same yearly rate applies in every year 2027–2031. Holding it flat in years 4–5 is still an assumption.
6. **Where the upper case lands.** It is spread in proportion to existing homes, because the comparison could not tell which kinds of places respond more (owner decision AQ-046; no size split beat one average).

## Data sources and cleaning steps

| Data | Use | Licence |
| --- | --- | --- |
| Census Building Permits Survey: Wisconsin places 2015–2025; all US places 2012–2025; state totals 1990–2025 | Baseline; repeal comparison; baseline range | Public domain |
| ACS 2020–2024 (housing units, population, rent) | Existing homes; matching comparison places | Public domain |
| Milwaukee Master Property file | Milwaukee's apartment permits, which the Census file under-counts | CC-BY |
| Parking Reform Network reform map (pinned commit) | Which places removed minimums, and how fully | MIT |
| Municipal codes and ordinances (46 places) | Checking each repeal: in force, dates, exceptions, other zoning changes | Public records, cited |

Cleaning is recorded in [HOUSING_BASELINE.md](../shared/HOUSING_BASELINE.md), [POLICY_TAXONOMY.md](POLICY_TAXONOMY.md) and [COMPARISON_PLAN.md](COMPARISON_PLAN.md) (deviations 1–4). Every download is fetched by script, with URL, date and SHA-256 recorded.

## Methodological approach

**Baseline.**
- Census permits are allocated to the 1,925 municipality pieces, and reconciled to the state through an explicit unallocated row.
- Each place is held at its 2023–2025 average. That window was chosen by a held-out-year test against trend and other window lengths.
- The range is Wisconsin's 10th–90th percentile five-year outcomes since 1990.

**Response.** A pre-registered before/after comparison, a difference in differences:
- each place's change in permits per 1,000 existing homes, minus the same change in its comparison places;
- averaged with each place weighted by its homes;
- tested by leaving one place out at a time, resampling, leaving one state out, and other checks.

**Scenario.** Option A (owner, 2026-10-26): central 0, upper at the high end of the likely range. Places already at the benchmark get 0.

## Limitations and known edge cases

- The sample is 74 places, and most repealed as part of a wider zoning rewrite. Parking's own effect cannot be fully separated out. Some places have only one or two years since repeal.
- No prediction tool (weighted regression, lasso, random or causal forest) and no city trait beat one average on places left out of the fit, so every Wisconsin place gets the same rate.
- The after period is three years. Larger projects may take longer to reach a permit.
- The places chose to repeal, so they may differ from places that did not.
- The Census permit data have reporting gaps. Milwaukee's apartments are estimated, and its 2025 figure is missing.
- The upper case is spread by homes, not by where minimums actually bind. Rural towns with few minimums get a share.
- The tool does not estimate rents, parking supply, traffic or street-parking spillover.
- **The high end may be understated (improvement round 1, 2026-10-31):** after data fixes, three versions of the high end (29,843, 38,230 and 49,712 permits over 2027–2031; [IMPROVE_R1_RESULTS.md](IMPROVE_R1_RESULTS.md)) all exceed the headline (19,818 then; 19,649 on the 74-place sample). The headline is kept by a rule set before running, but it is the lowest of the four, and the high end is uncertain by about 2×. The central case, about zero, holds in every version. Round 2 (only apartment-scale reforms disqualify comparison places, V7: 29,307; plus California, Oregon and Washington state laws, V7s: 27,671; [IMPROVE_R2_RESULTS.md](IMPROVE_R2_RESULTS.md)) also exceeds it. San Jose and Austin fell 1–3 short of 20 stand-ins, and the owner kept 19,818 (2026-10-31).
- **Timing of place traits (audit 2e, 2026-10-29):** population (used to match comparison places), existing homes (the rate's denominator), relative rent and the metro flag all come from ACS 2020–2024. That is after most repeals (2016–2024). If a repeal raised a place's growth, its 2020–2024 homes and population are a little higher, which lowers its measured rate slightly and can shift its comparison window. The trait tests that used rent and metro (none passed) share this caveat. Pre-repeal values would need ACS 5-year tables from before each repeal.
- Whether evidence from cities that repealed by choice may stand in for a statewide law is still open: office-hours question 26.
- **The current-law baseline may run low (no-reform model, 2026-10-31; [NO_REFORM_MODEL_RESULTS.md](NO_REFORM_MODEL_RESULTS.md)):** a "same pace as before" baseline was tested on places with no parking reform nationwide, on places and years held out. It is the best predictor for single places, but its totals came out at 0.83 of what was actually permitted, and at 0.78 in Wisconsin's 2021–2025 back-test. The test years include the 2020–2022 boom. In the full model runs ([BASELINE_MODELS_RESULTS.md](BASELINE_MODELS_RESULTS.md)) no model beat same pace on held-out cities, and on held-out state totals tree models only matched same pace with a national level adjustment. A boosted-trees model gives 118,417 for Wisconsin (round 6, after an audit-found leak and unreliable permit-file population were fixed; earlier rounds gave 114,042 and 124,582). It is shown as a sensitivity.
- The baseline and the bundle rebuild exactly from the committed reference tables. A full rebuild from raw data follows the order in [REBUILD.md](REBUILD.md).

## Sensitivity notes

Five-year totals, 2027–2031, in additional permits unless noted. All are in the tool under "How sure".

| Changes | Case | Value |
| --- | --- | ---: |
| The statewide total | Resampling the 76 real places (earlier high end) | 19,186 |
| The statewide total | Only buildings of 2 or more units counted (resampling) | 10,373 |
| The statewide total | Without San Francisco (resampling) | 24,520 |
| The statewide total | Combined with California's transit-area law | 15,138 |
| The statewide total | First 24 places only (earlier estimate) | 29,662 |
| The statewide total and where it lands | Prediction by city size and setting (first 24 places) | 32,135 |
| The statewide total and where it lands | Towns left out | 13,866 |
| The statewide total and where it lands | Places that partly removed minimums left out | 19,649 |
| The statewide total | Cleaned data, undated reforms kept as comparisons (placebo, round 1) | 29,843 |
| The statewide total | Cleaned data, strict comparison cleaning (resampling, round 1) | 38,230 |
| The statewide total | Cleaned data, strict comparison cleaning (placebo, round 1) | 49,712 |
| The statewide total | Cleaned data, only apartment-scale reforms disqualify comparisons (placebo, round 2, V7) | 29,307 |
| The statewide total | As above, plus CA, OR and WA state laws (placebo, round 2, V7s) | 27,671 |
| Current law only | Census as published for Milwaukee | 118,822 permits under current law |
| Current law only | Boosted-trees no-reform model (round 6: homes from the ACS release ending at each origin; scaled to the v3 central) | 119,750 permits under current law |
| Current law only | If recent strength continues (random forest, scikit-learn; full 2020–2025 level higher) | 134,323 permits under current law |

Stability (first 24 places): leaving one state out at a time gave an average effect of −2.47 to +0.09 permits per 1,000 homes per year.

## Intended users and appropriate use cases

Wisconsin legislators and staff asking whether a statewide parking repeal would raise housing production.
- **Appropriate:** reading the result as "little or no measurable change within five years, with a stated high end", and seeing where that high end would fall.
- **Not appropriate:** reading municipal figures as local forecasts; using them to judge a parking repeal's effect on rents or parking supply.
