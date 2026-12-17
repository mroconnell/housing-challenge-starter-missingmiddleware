# Model and Assumptions Overview

Missing Middleware's Wisconsin housing reform tool · Dec 14, 2026 · Ryan William O'Connell

## 1. Purpose and scope

Missing Middleware estimates how many extra homes three state housing reforms would add in Wisconsin over five years, compared with current law.&#32;

The tool shows each result as a projected range, not a single number. Our goal for every range is to catch the right answer 9 times out of 10 so that legislators are informed about the impact of these benchmark policies.

Each range is built and tested in its own way, and section 4.1 names each one and how often it held.

### 1.1 The questions

If Wisconsin adopts different housing reforms, how many additional homes will be produced statewide over five years?

For each of the three benchmark reforms, compared with the baseline (current law), we establish four things:

1. how housing permits change relative to the baseline;
2. what drives the differences;
3. how sensitive results are to key inputs and assumptions;
4. what the model cannot tell policymakers.

### 1.2 Results at a glance

| Scenario | What is counted | Projected range, Years 1–5 | Central figure |
| --- | --- | --- | --: |
| Baseline (current law) | All homes in issued building permits | 53,834 to 208,537 homes | 118,148 homes |
| ADUs | ADU permits the law produces | 8,674 to 21,328 ADU permits | 13,601 ADU permits |
| Middle housing | Extra homes in 2–4 unit buildings | −482 to +4,515 home permits in 2-4 unit buildings | +1,570 home permits in 2-4 unit buildings |
| Transit-oriented development (TOD) | Extra homes near qualifying rail stations | 493 to 2,157 home permits | 1,318 home permits |

### 1.3 Scope

| Item | Choice |
| --- | --- |
| State | Wisconsin |
| Time | Years 1–5. The law takes effect on 1 January of Year 1. Each reform’s timing over Years 1–5 is measured in the places studied. |
| Outcome | Homes in issued building permits, counted on the date the permit is issued. |
| Area | The whole state. In some of the scenarios, results are also split across 1,925 cities, villages and towns, 72 counties, 99 Assembly districts and 33 Senate districts. |
| Reforms modeled | ADUs, middle housing, and transit-oriented development |
| Benchmark reform | A benchmark reform is one simple statewide version of a reform. It is defined the same way in every state, so results can be compared across reforms and across states.&#32; |
| Users | Wisconsin state legislators and their staff. Local officials, agency analysts and researchers can also use it (section 7). |

### 1.4 Why building permits

We chose homes in issued building permits for three reasons.

1. Permits come early in the building process. So even recent reforms give us more years of data.
2. Permit data exist in every state. The Census Building Permits Survey covers every state, by place, by year and by building size.
3. Our models need all three of those cuts: place, year and building size.

Building permits track the homes that get built. The Census Bureau’s housing unit estimates, built mainly from building permits, came within 0.3% of the 2000 Census count nationally and within 1.5% on average by state (Devine and Coleman, 2003). The American Community Survey sets its housing unit totals to those same estimates (U.S. Census Bureau, 2025). Legislators and staffers also use permits to track progress on housing reform.

### 1.5 What the tool avoids

- It does not forecast development costs,  occupancy rates, rents, prices, displacement, traffic or transit ridership.
- It does not forecast any single lot or project.
- It does not forecast effects after Year 5.

## 2. Core assumptions and their rationale

At the heart of this project, we hold a core assumption that Wisconsin will respond to each law like other real places we have studied with similar reforms. By studying real reforms around the country, we can offer a projected range of additional homes each reform is likely to produce.

Beyond that, we hone in on a different subset of building permits for each scenario, and we assume that the incremental increase in this permit type does not draw production away from the baseline which contains all permit types. For example, we have evidence that statewide ADU reform leads to increased ADU production and we assume that this is not coming at the cost of other home permits.&#32;

Each assumption we make to apply these predictions to Wisconsin is described and justified below.

### 2.1 Assumptions shared by every scenario

The tables below give each assumption in short form. The companion [Assumptions Detail](https://claude.ai/artifact/4UiA2j2UMnwDEf5MMQUFnM) document gives the full choice, rationale and source for every row.

| Assumption | Type | Choice | Rationale | Source |
| --- | --- | --- | --- | --- |
| Reform homes add to the baseline. | Economic | Nothing is taken from other permits. | Side checks found no clear drop elsewhere. | 4.4, 4.5, 6 |
| Each reform keeps its own timing. | Behavioral | Timing is measured for each reform. | A shared made-up ramp would hide real differences. | 2.3–2.5 |
| Ranges have no zero floor. | Method | A range may go below zero. | A floor hides lower-confidence readings | 4.1 |

### 2.2 Baseline assumptions

| Assumption | Type | Choice | Rationale | Source |
| --- | --- | --- | --- | --- |
| Permits continue at the recent average. | Economic | 2023–2025 yearly average × 5, with no trend. | Of 9 rules tested on past state totals, it is the simplest, and its typical miss was within 4% of the best. | 4.2 |
| The range comes from past misses. | Economic | Central × 0.456 to × 1.765. | This caught 88.3% of 600 past state checks, and 12 of 12 in Wisconsin. | 4.2 |
| Census counts are  predictive as published | Method | No adjustments. | This works in every state. Two tested adjustments were dropped. | 6.1 |
| The baseline includes most homes the reforms target. | Method | No adjustments. | Each reform's count then adds to the baseline. | 2.3 |
| Places and building sizes keep recent shares. | Land use | Shares from 2023–2025 permits. | They always add up to the state total. | 4.2 |

### 2.3 ADU assumptions

| Assumption | Type | Choice | Rationale | Source |
| --- | --- | --- | --- | --- |
| The law covers every single-family lot. | Land use | 1,839,569 homes. | Scenario definition | ACS |
| Wisconsin places respond like places in the 7 law states. | Behavioral | One pooled model of CA, WA, OR, MA, ME, RI and UT. Every place, Madison included, follows it. | When we hid each state in turn, 5 of 6 landed inside the range built from the others. One rule for every place keeps the model the same in any state. | 4.3, 6.2 |
| Rates are learned from ADUs on single-family lots. | Method | California’s ADUs on apartment and other multifamily lots are removed. Other states are used as published. | The benchmark law allows ADUs only on single-family lots. Only California publishes lot-level data that lets us remove the others. | 4.3, 6.2 |
| Home value, income and home count set the response. | Economic | Each place’s rate depends on its median home value, median household income and number of single-family homes. | These three facts cut the hold-out miss by about a quarter. | 4.3, 6.2 |
| The range comes from hold-out misses. | Method | Central ÷ 1.57 to × 1.57. | When we hid each of 6 states in turn, the typical miss was 0.223 on the log scale, about 25%. The range widens that for a sample of only 6 states. Six states are too few to measure a bias, so the model’s average lean is not taken out. | 4.3, 6.2 |
| ADUs build up over three years. | Behavioral | 60%, 77% and 80% of full size in Years 1–3, then 100%. | This is the average path the 7 law states followed in the first years after their laws. | 4.3, 6.2 |
| Uptake levels off after Year 4. | Behavioral | Years 4 and 5 both use the model’s “4 or more years since the law” level. No further rise is assumed. | This keeps the model on years seen in the studied states. Only CA (Years 4–6) and UT (Year 4) reach that level, so Years 4–5 lean on CA. CA rose about 6% from Year 4 to Year 5. Sensitivities are in 6.2. | 4.3, 6.2 |
| 42% of today’s ADUs already appear in Census permits. | Method | Adjust sensitivity for non-reform ADU baseline by xx units | Comparing state and Census counts for the same California places, 2018–2025, gives 42%. By city, the share ran from none to about half. | 6.2 |
| Partly covered states stand for the whole state. | Method | Each state’s count is scaled up to the whole state by the share of single-family homes in reporting towns. | A rate needs ADUs and homes from the same towns. The reports cover towns with 31% to 87% of each state’s homes, so unscaled counts would understate the rate by 13% to 69%. | 3.1, 6.2 |
| Home values are capped at what the model has seen. | Economic | Capped at California's highest. | This moves homes between places, not the state total. | 4.3 |
| Each state’s law strength follows published research. | Land use | CA stronger; WA, OR, MA and ME at benchmark; RI and UT weaker. All 7 stay in the model. | Pew (2026) and Mercatus (2025) rate the laws this way. Keeping all 7 uses every state with a statewide law and a usable ADU count. | 4.3, 6.2 |
| A law year starts when the state law changed local rules. | Method | Washington counts from mid-2025, when its cities had to comply. | Washington’s 2023 law gave cities until mid-2025 to adopt compliant rules, so earlier years ran under the old local rules. | 4.3, 6.2 |
| Each year’s rate uses that year’s count of homes. | Method | ACS 2020–2024 homes, moved back or forward each year by one-unit building permits. | States add homes every year. Matching the count to the year keeps early rates from reading low and recent rates from reading high. | 4.3, 6.2 |
| ADUs built with a new house on an empty lot are counted. | Method | State counts are used whole. | Once the house is built, the lot is a single-family lot, so the benchmark law covers these ADUs too. They are a small share: 4.9% in 18 cities where records let us split them out. | 6.2 |
| The result counts all ADUs the law produces, not only extra ones over today. | Method | Nothing is subtracted for today’s ADUs. | Subtracting them needs Wisconsin city permit records and coded local rules. Most of those cannot be fetched by script and reused under their terms. | 6.2 |
| No adjustment is made for market heat before each law. | Economic | Each state’s rate is used as measured. | Hot and cold markets before the laws roughly cancel across the 7 states. | 6.2 |

### 2.4 Middle housing assumptions

| Assumption | Type | Choice | Rationale | Source |
| --- | --- | --- | --- | --- |
| The law covers every single-family lot. | Land use | 1,839,569 homes. | Every such lot is eligible. | ACS |
| The studied rate holds in Wisconsin. | Behavioral | +0.23 per 1,000 single-family homes a year (−0.07 to +0.65). | Measured in 4 law states. | 4.4 |
| Extra homes are counted in 2–4 unit permits. | Method | Census 2–4 unit buildings. | Census counts these in every state. | 4.4 |
| Townhomes and 5–6 unit buildings are left out. | Method | Shown only as a comparison line of −581 / +1,891 / +5,440 | Census cannot separate them cleanly so we are guessing at incrementality. | 6.3 |
| Similar places without a law show what the law places would have done. | Method | Places ½–2× the size, same region, reported permit counts only. | Places of similar size in the same region face similar markets. Reported counts avoid Census estimates for places that did not report. | 4.4, 6.3 |
| Middle homes do not replace other homes. | Economic | Nothing is subtracted. | No drop was seen in other sizes, though the data are noisy. A count of all building sizes shows no drop either (6.3). | 4.4 |
| The first year is slow. | Behavioral | Year 1 = −21% of full size, then 100%. | This is the average first year in 3 states (post hoc). | 4.4 |
| Years 2–5 stay at the average rate seen so far. This is a large assumption. | Behavioral | Held level. No later ramp-up or dip is assumed. | No law state has a Year 5 yet, and only OR and CA have a Year 4. Census permits for 2026, due spring 2027, add Year 5 for OR and CA and Year 4 for VT. Sensitivities are in 6.3. | 4.4, 6.3 |

### 2.5 TOD assumptions

| Assumption | Type | Choice | Rationale | Source |
| --- | --- | --- | --- | --- |
| Only rail stations qualify. | Land use | The Hop, Kenosha streetcar and Kenosha Metra: 17 stations. Omitting bus rapid transit leaves out 3,646 to 15,941 potential home permits. | Every studied place was rail, so we can’t prove incrementality on bus rapid transit | 4.5, 6.4 |
| Wisconsin responds like the 11 study places. | Behavioral | Each place’s gain compares rezoned stations with other stations in the same city, before and after the rezoning. | Each pair shares a city, a market and the same years, so citywide swings cancel out. | 4.5, 6.4 |
| Each city zones a district on over 15% of the lot acres within ¼ mile of each station. | Land use | By-right, up to 85 ft, no parking minimums. The main estimate uses the average gain per acre of all ¼-mile land, so it does not change with the district share. | The studied districts covered about 12% of the lots and 18% of the acres near their stations, close to the law’s 15%. | 4.5, 6.4 |
| Smaller cities respond like the average study place. | Behavioral | 34.21 extra homes per 100 lot acres a year, the same in every place. | Neither city size nor 91 other place traits predicted hidden places better than the plain average. | 4.5, 6.4 |
| Homes follow an S-curve over Years 1–5. | Behavioral | 2.5%, 12.4%, 36.7%, 36.3%, 12.1%. | It fit hidden places' timing best (post hoc). | 4.5, 6.4 |
| Extra homes are spread by lot acres. | Land use | Each area gets its share of ¼-mile lot acres. | The rate was measured per acre of ¼-mile land, so acres are the natural way to share it out. | 4.5, 6.4 |
| The gain counts building on all land within ¼ mile of a station, not only on rezoned lots. | Method | The rate is measured per 100 acres of all lot acres within ¼ mile. | A district changes what can be built near the station as a whole, so the whole ¼ mile is the unit. | 4.5 |
| Homes in the district are not simply moved from lots nearby. | Economic | Nothing is subtracted for lots outside the district. | In the edge test, rezoned lots gained and lots just outside the boundary showed no drop. Only 5 of the 11 places had lots that were alike on both sides before rezoning. | 6.4 |
| The effect includes parking relief. | Land use | 7 of the 11 places dropped parking minimums and 2 cut them partly. The effect is measured with them. | The benchmark law also has no parking minimums, so the measured bundle matches the law. | 4.5 |
| Distance runs from station center to lot center. | Method | Stop points within 150 m form one station. | The same rule is used in every study place and in Wisconsin, so distances compare like with like. | 4.5 |
| Homes near qualifying stations are the 2020 census homes in blocks whose centre lies within ¼ mile of a qualifying station. | Method | 12,924 homes. Each place’s current-law permits near qualifying stations are its Census-permit baseline times its share of homes near those stations. | The law’s extra homes do not depend on this rule, because the district is set by rail stations within ¼ mile. | 6.4 |

## 3. Data sources and data cleaning steps

When possible, we use national data sets that work the same way for as many states and places as possible: the Census Building Permits Survey, the American Community Survey (ACS), TIGER/Line boundaries and the National Transit Map.

The ADU scenario adds ADU counts published by 7 state agencies. The TOD scenario fetches 85 public datasets by script from city, county, state and federal sites. Two ADU sources have saved fallback copies: the BuildinganADU California sheet and the Massachusetts ADU Tracker, whose site refuses scripts, so its copy is used on every build. TOD has saved copies for 7 of its 11 places. The Maine and Utah reports and 4 TOD places (New York, Philadelphia, Chicago and Saint Paul) do not allow a saved copy, so they are always fetched live.

We checked the terms of every dataset. Every input that feeds a tool number is downloaded by a script in the repository, or, where a site refuses scripts (Massachusetts), read from a saved copy checked by its SHA-256. Each download records its URL, date, size and SHA-256 checksum. Raw files are not committed, except saved fallback copies for sources whose terms allow it. Full source, version, access date, licence and limitations for every dataset are in [DATA\_PROVENANCE.md](https://github.com/mroconnell/housing-challenge-starter-missingmiddleware/blob/main/docs/DATA_PROVENANCE.md).

### 3.1 Datasets and how we prepared them

| Dataset | Publisher | What we use it for | How we prepared it |
| --- | --- | --- | --- |
| Building Permits Survey: state, county and place files, 1990–2025 | U.S. Census Bureau | The baseline; homes in 2–4 unit buildings in middle housing law and comparison places | Baseline: used as published, the same way in every state. Middle housing: only places reporting all 12 months in every year are kept; places with their own 2–6 unit reform are left out; each law-state place is matched to comparison places of ½ to 2 times its population. |
| American Community Survey 5-year, 2020–2024 | U.S. Census Bureau | Single-family homes, home value and household income by place, for every reform | For ADU rates, each year's homes are moved back or forward from 2020–2024 by one-unit building permits. |
| TIGER/Line boundaries and 2020 census blocks; Assembly and Senate districts, 2024 | U.S. Census Bureau; Wisconsin LTSB | Places, counties and legislative districts | Places that cross a county or district line are split by census block. |
| State ADU counts: California HCD Annual Progress Reports (2018 onward) and the BuildinganADU sheet of earlier HCD data (before 2018), Washington OFM, Oregon DLCD, Massachusetts EOHLC, Maine MOCA, Rhode Island EOH, Utah DWS | Each state agency | ADU permit rates in the 7 law states | Where the data list each permit by parcel (California), counts are capped at 2 ADUs per parcel and ADUs on multifamily parcels are removed. The other states publish town or state totals, which are used as published. Counts from states where only some towns report are scaled up by the reporting towns' share of homes. A law year starts once the state law has changed a place's rules. |
| National Transit Map | U.S. DOT (BTS) | Stations in Wisconsin and in the study places | Every boarding stop inside Wisconsin is kept, then limited to rail, streetcar and commuter rail. |
| Statewide parcels (V12) | Wisconsin DOA and State Cartographer | Lot acres within ¼ mile of Wisconsin stations | Only lot land counts, so streets are left out. |
| City permit, parcel and zoning files for the 11 TOD study places | Each city or county | Homes permitted near reform and comparison stations | Duplicate and staged permits are removed, and yearly counts are checked against the Census survey. Lots are counted once where rezonings overlap. Missing lot sizes are filled from Census block areas. Hotels, dorms and care homes are zeroed where the city's use codes mark them. |
| Census 2010 blocks, LODES job counts, EPA Smart Location Database | U.S. Census Bureau; EPA | Station traits for supporting checks | None. |

### 3.2 Data rules we follow

1. **Scripted fetch.** The model and tool cannot depend on data that is not fetched by script.
2. **Terms test.** A source fails if it bars scripts, forbids our use, is restricted or personal, or is rehosted without permission to redistribute.
3. **Fallback order.** The build tries the live source first. Where terms allow, it then uses a locked saved copy, checked against its checksum, and flags "using saved copy". Otherwise the input is left out and flagged.
4. **No personal data.** No addresses, parcel numbers or permit numbers are committed. The tool never shows a single lot.

### 3.3 Data used only in development

These were used to check or calibrate during development. They are not inputs to any tool number.

| Data | Use | Why not in the tool |
| --- | --- | --- |
| Milwaukee building permits and Master Property file | Checked the Census baseline for Milwaukee | City data that no other state can repeat the same way |
| 11 Wisconsin city permit files and 37 coded local ADU rules | The "minus today's ADUs" sensitivity | Sensitivity only. Most Wisconsin city sites state no reuse terms. |
| Pew (October 2026) and Mercatus (2025) | Law-strength labels; outside check on ADU rates | Pew's counts come from purchased ATTOM data, so we cite findings and do not use the data. |
| AI-made lot labels (TOD, November 2026) | Agreement test against scripted rules | Not repeatable, so dev-only behind a switch |

## 4. Methodological approach

We chose a simple, explainable method over forecasting complexity, because clear, honest, policy-relevant insight matters more than an arbitrarily precise forecast. For every reform, we show the likely direction, size, uncertainty and drivers of the effect. For transit-oriented development, we also define "qualifying station" and justify our distance threshold.

The same five steps run for every reform.

### 4.1 Logic flow

1. **Find real places.** We find places that passed each reform and publish data that we can fetch by script and that their terms let us use.
2. **Before and after.** We count homes permitted before and after each reform.
3. **Compare.** Where the data allow, we compare reform places with similar places that did not reform, over the same years.
4. **Model and test.** We build one model per reform. Where possible, each reform shows two tests side by side: a hold-out prediction (hide a place, predict it from the others) and a fake-law test (run the same method on places with no law). Where a test is not possible, we say why.
5. **Apply to Wisconsin.** We apply each model to Wisconsin's homes or land, then add up to the state, counties and districts.

Every model works on a rate, then turns the rate into a count. The rate fits what the reform acts on.

| Scenario | Rate the model measures | Wisconsin base it is applied to |
| --- | --- | --- |
| Baseline | Homes permitted per year | Wisconsin's 2023–2025 Census total |
| ADUs | ADU permits per 1,000 single-family homes per year | 1,839,569 single-family homes |
| Middle housing | Extra homes in 2–4 unit buildings per 1,000 single-family homes per year | 1,839,569 single-family homes |
| TOD | Extra homes per 100 lot acres per year, within ¼ mile of stations | 770 lot acres near qualifying stations |

We do not model reforms as changes to the all-homes baseline. The baseline range is 3.9 times as wide at the top as at the bottom, so a reform with the potential to add 10,000 homes is still smaller than the baseline's own uncertainty.&#32;

Instead, counting specific subsets of permits, comparing with similar places, and testing against fake laws is how each reform model reaches a useful projected range. Each reform’s law dates are listed in section 8 (Laws).

**How each range is built.** Every range shares one goal: to catch the right answer 9 times out of 10. The four ranges reach for that goal in different ways, so each has its own label.&#32;

| Scenario | Projected range: method label | How it is built | How often it held in tests |
| --- | --- | --- | --- |
| Baseline | 90% prediction interval | Replays the forecast rule on every state's past five-year totals | 88.3% of 600 checks in other states (2009–2020); 12 of 12 in Wisconsin |
| ADUs | 90% hold-out range | Sized from the misses when each law state is hidden and predicted from the others | 5 of 6 states (83%). Too few states to confirm 90%. |
| Middle housing | 90% effect interval from fake law states | The spread of the same method run on 10,000 sets of fake law states, placed around the measured effect | 4 of 4 states, each against a range sized for one state. A weak check: 4 of 4 happens about 2 times in 3 even when a range is exactly right. |
| TOD | 90% effect interval from fake reform stations | The spread of the same method run on 10,000 sets of fake reform stations, placed around the measured effect | 7 of 10 cities (70%) in a hold-out check |

### 4.2 Baseline

**Scenario definition.** The baseline is the number of new homes Wisconsin would permit in Years 1–5 if current law and recent market conditions stay as they are. It counts every home in a building permit as the U.S. Census Bureau reports it ("housing units authorized"), for all building sizes from single-family houses to large apartment buildings. Every reform scenario is measured as homes added to, or taken away from, this number.

**Logic flow.**

*Diagram, drawn in the PDF ([MODEL_AND_ASSUMPTIONS_OVERVIEW.pdf](MODEL_AND_ASSUMPTIONS_OVERVIEW.pdf)): Wisconsin's recent permit pace sets the baseline: 118,148 homes (baseline logic flow · 5 steps)*

1. A script downloads the Census Building Permits Survey state files for 1990–2025. The output is homes permitted each year for every state and DC, split by building size (1 unit, 2 units, 3–4 units, 5 or more units).
2. From those files, we take Wisconsin's three most recent years, as published and with no edits: 21,494 homes in 2023, 23,826 in 2024 and 25,569 in 2025, or 70,889 homes over three years.
3. We average those three years and multiply by five: 23,630 homes a year, or 118,148 homes over Years 1–5. “How the rule was chosen” below explains why we use this rule.
4. To size the range, we replay the same rule for all 50 states and DC for every start year from 1992 to 2020, and compare each forecast with the homes actually permitted in the five years that followed. The output is the spread of the actual-to-forecast ratios.
5. We pick the narrowest pair of ratios that holds the actual result 90% of the time when each state is left out of its own test: a low multiplier of 0.456 and a high multiplier of 1.765.
6. Applying those multipliers to the central estimate gives the range: 53,834 to 208,537 homes. It does not cover a crash like 2008, which no tested rule foresaw.
7. For the town and county views, we give each Census place its own 3-year average and scale those by building size. The places plus the Census "unallocated" row add up exactly to the 118,148 state total. The building-size split follows the same shares: 62,915 homes in 1-unit buildings, 7,780 in 2-unit, 642 in 3–4 unit and 46,812 in 5+ unit buildings.

**Equation.** For Wisconsin, with P(y) the homes permitted in calendar year y:

```latex
B = 5 \times \frac{P_{2023} + P_{2024} + P_{2025}}{3}
```

```latex
B_{low} = 0.4556 \times B, \qquad B_{high} = 1.7650 \times B
```

**How the rule was chosen.** A test locked before results compared 9 rules. Each rule forecast five-year totals for 51 states from 21 start years (2000–2020), using only data available at the time. The score was the typical miss of the five-year total, on the log scale (lower is better).

| Rule | Score |
| --- | --: |
| Flat 3-year average (chosen) | 0.336 |
| Regional pooling | 0.332 |
| 3-year average pulled toward the long-run rate | 0.324 |
| Flat 5-, 7- or 10-year average | 0.366 to 0.390 |
| Long-run rate per existing home | 0.401 |
| Trend lines | 0.398 and worse |

Two rules scored slightly better: pulled toward the long-run rate (0.324, 3.7% better) and regional pooling (0.332). Both are more complex, and the better one got almost all of its gain from the recovery after 2008, so we kept the simpler flat rule.

**Tests.**

| Test | Result |
| --- | --- |
| Hold-out: each state's range built without that state, forecasts made 2009–2020 | 88.3% of 600 checks in the other 50 states; 12 of 12 in Wisconsin |
| Fake-law test | Not applicable: the baseline models current law. |

### 4.3 ADUs

**Scenario definition.** The benchmark law lets every lot with a single-family home in Wisconsin add one ADU of up to at least 600 sq ft, with no extra parking. It applies in all 1,925 cities, villages and towns.

**Logic flow.**

*Diagram, drawn in the PDF ([MODEL_AND_ASSUMPTIONS_OVERVIEW.pdf](MODEL_AND_ASSUMPTIONS_OVERVIEW.pdf)): Seven law states' ADU rates, applied to Wisconsin: 13,601 permits (ADU logic flow · 6 steps)*

1. We take Wisconsin's 1,839,569 one-unit detached homes (Census ACS 2020–2024, table B25024) in its 1,925 cities, villages and towns, with each place's median home value, median household income and number of homes. This is the base every rate is applied to.
2. We fetch ADU permit counts by script for the 7 states with a statewide ADU law and usable counts: California, Washington, Oregon, Rhode Island, Massachusetts, Maine and Utah. We divide each count by its reporting share and by that year's single-family homes. That gives 2,677 rows of ADU permits per 1,000 single-family homes per year.
3. From California's places, the model learns, on the log scale, how the rate changes with a place’s home value relative to its state, its income and its number of homes, and how it builds up in the years after a law: 60%, 77% and 80% of the full effect in Years 1–3, then 100% in Years 4 and 5.
4. Across the 7 states, the model estimates a common level for a typical place once the law has been in force for 4 or more years: about 1.49 ADU permits per 1,000 single-family homes per year.
5. Applying that level to Wisconsin's own mix of home values, incomes and sizes gives a statewide full-strength rate of 1.771 ADU permits per 1,000 single-family homes per year. That total is spread across places by home value alone. No place goes below 0.2345 a year, a minimum taken from Madison's own 2022–2025 permits (0.1876 divided by 0.8). Each place’s value gap is capped at the largest seen in California.
6. Multiplying 1,839,569 homes by the rate in each year (1.064, 1.367, 1.422, 1.771 and 1.771 per 1,000) gives 1,957, 2,515, 2,616, 3,257 and 3,257 permits, or 13,601 ADU permits over Years 1–5.
7. For the range, the model hides each of the 6 non-California states in turn and predicts it from the others. The root mean square log miss is 0.223. Multiplying that by 2.015 (the t value for 5 degrees of freedom) gives a factor of 1.568 either side of the central: 8,674 to 21,328.

**Places studied.** California’s data cover 457 cities and counties. Coverage of each state's single-family homes: Rhode Island 81–87%, Massachusetts 81%, Utah 80%, Maine 73%, Washington 52% (outside Seattle) and Oregon 31% (32 cities). Vermont is out: it had only a one-county inventory and no licence.

**Equation.** For each Wisconsin place a and year t:

```latex
\text{ADU}_{a,t} = \frac{H_a}{1000} \times y_a \times \text{ramp}_t
```

| Symbol | Meaning |
| --- | --- |
| H(a) | Single-family (one-unit detached) homes in place a |
| y(a) | The with-law rate at full size: ADU permits per 1,000 single-family homes per year |
| ramp(t) | 0.601, 0.772, 0.803, 1.0 and 1.0 in Years 1–5 |

**Worked example: Madison.** H = 53,292 single-family homes and y = 2.351. ADU permits over Years 1–5 = 53.292 × 2.351 × (0.601 + 0.772 + 0.803 + 1 + 1) ≈ 523. By year: 75.3, 96.7, 100.6, 125.3 and 125.3.

**Range.** Step 7 gives the hold-out miss (0.223) and the t value (2.015):

```latex
\text{range} = \text{typical} \times e^{\pm 2.015 \times 0.223} = 13{,}601 \times [0.638,\ 1.568]
```

**Tests.**

| Hidden state | Observed rate | Predicted rate | Log miss | Inside its range? |
| --- | --: | --: | --: | --- |
| Washington | 0.77 | 1.00 | +0.265 | Yes |
| Oregon | 0.90 | 1.37 | +0.419 | No |
| Rhode Island | 1.13 | 1.09 | −0.028 | Yes |
| Massachusetts | 0.92 | 1.17 | +0.235 | Yes |
| Maine | 1.24 | 1.17 | −0.057 | Yes |
| Utah | 1.29 | 1.39 | +0.081 | Yes |

Rates are ADU permits per 1,000 single-family homes per year. California is not hidden, because its law is stronger than the modeled law (several ADUs per lot, enforced by a funded state agency). Section 5.3 gives a post hoc check. This is a small sample: with 6 states, a correctly sized 90% range catches all 6 only about 53% of the time.

**Fake-law test: not possible.** No state without a statewide ADU law publishes a statewide ADU count. Census permits have no ADU category, so fake law states have no ADU data to test on.

**Richer models.** A test with 98 variables failed to predict hidden states better than the simple model. Neither did 20 single Census variables.

### 4.4 Middle housing

**Scenario definition.** The middle housing scenario models a Wisconsin state law that allows 2 to 6 homes, including townhouses, on every lot now zoned for one house. It covers all 1,839,569 single-family homes in Wisconsin (Census American Community Survey 2020–2024, detached and attached), with no places left out. The outcome is extra homes permitted in buildings with 2 to 4 units, as the Census counts them, on top of the all-housing baseline, summed over Years 1–5. Homes in 5–6 unit buildings, and townhouses that the Census files as single homes, are shown separately, not added to the main number.

**Logic flow.**

*Diagram, drawn in the PDF ([MODEL_AND_ASSUMPTIONS_OVERVIEW.pdf](MODEL_AND_ASSUMPTIONS_OVERVIEW.pdf)): Middle housing: +1,570 homes, a range that crosses zero (middle housing logic flow · 6 steps)*

1. From each state's statute text, we list every state with a statewide law allowing 2 or more homes on single-house lots, and the date it took effect. We keep the four with at least two full years of permit data by 2025: Oregon, California, Maine and Vermont.
2. From the Census Building Permits Survey place files, we take homes permitted each year in 2–4 unit buildings for every permit-issuing place, for years before and after each law (for example, Oregon 2015–2019 against 2023–2025).
3. We divide each place's permits by its single-family homes from the American Community Survey, which gives homes permitted per 1,000 single-family homes per year. We compare each place in a law state with places of half to twice its population in the same Census region, in states with no such law.
4. Across the four states, the law places' rate rose by 0.225 extra homes in 2–4 unit buildings per 1,000 single-family homes per year relative to their comparison places (about +33%).
5. We repeat the same steps on 10,000 fake sets of four states, drawn from 34 states with no such law. Their spread gives a 90% range of −0.069 to +0.648 extra homes per 1,000 single-family homes per year.
6. We multiply each rate by Wisconsin's 1,839,569 single-family homes. That gives about +415 extra homes in 2–4 unit buildings per year at full size (range −127 to +1,193 per year).
7. For timing, Year 1 gets the measured first-year share of about −21% of full size (the average of Oregon 2022, California 2022 and Vermont 2023), and Years 2–5 get full size. So the five-year total is +1,570 extra homes in 2–4 unit buildings (projected range −482 to +4,515).

**Places studied.** 450 law places (307 cities and villages, 143 towns), compared with 2,074 similar places in 8 states with no such law. Law places by state: Oregon 66, California 224, Maine 85 and Vermont 75.

**The comparison (difference in differences).** For each law state, the statistic is a pooled log rate ratio, weighted by homes:

```latex
D = \log\frac{R^{law}_{after}}{R^{law}_{before}} - \log\frac{R^{comp}_{after}}{R^{comp}_{before}}
```

where R is homes in 2–4 unit buildings permitted per single-family home per year. The difference in homes per 1,000 single-family homes per year is reported second.

| State | Law places before → after | Comparison places before → after | Difference |
| --- | --- | --- | --: |
| Oregon | 0.69 → 0.77 | 1.39 → 0.91 | +0.56 |
| California | 0.66 → 0.53 | 0.86 → 0.68 | +0.05 |
| Maine | 0.85 → 0.94 | 0.29 → 0.25 | +0.12 |
| Vermont | 0.63 → 0.76 | 0.29 → 0.24 | +0.17 |

All figures are homes in 2–4 unit buildings per 1,000 single-family homes per year.

**Equation for Wisconsin.**

```latex
\text{extra} = \frac{H}{1000} \times r \times \sum_{t=1}^{5} \text{timing}_t, \qquad \text{timing} = (-0.214,\ 1,\ 1,\ 1,\ 1)
```

Here H = 1,839,569 and r is the measured rate (steps 4 and 5 above give the results). Each place gets a share in proportion to its single-family homes.

**Tests.**

| Test | Result |
| --- | --- |
| Fake-law test | The same statistic was run on 10,000 sets of 4 fake law states. The real result sat at the 85th percentile. A clear reading needed the 95th, fixed before the count, so the test reads "we do not know". |
| Hold-out prediction (post hoc, 14 December 2026) | Each state was predicted from the mean of the other three. RMS miss = 0.27 per 1,000 single-family homes per year, or about 1,849 homes over Years 1–5 in Wisconsin terms. Each state's range is the prediction plus the 5th–95th percentile spread of single fake law states run with that state's years. 4 of 4 states landed inside. These ranges are 6,700 to 13,600 homes wide, because each is sized for one state, not for the four-state average. |
| Leave one state out | Mean differences of +0.11 to +0.28, all positive. |

The measure (2–4 unit homes) and the four states were chosen after raw state trends in this measure had been seen. Every headline from this test carries that disclosure.

### 4.5 Transit-oriented development

**Scenario definition.** The modelled law requires by-right apartment districts on over 15% of the lot acres within ¼ mile of qualifying rail, streetcar and commuter rail stations. The districts allow buildings up to 85 ft (7 stories), with no parking minimums. In Wisconsin today that covers about 770 lot acres around 17 stations: Milwaukee's streetcar (The Hop), the Kenosha streetcar and Kenosha's Metra station. The outcome is extra new homes of every building size on that land, beyond what current law would bring, over Years 1–5 after the law takes effect.

**Logic flow.**

*Diagram, drawn in the PDF ([MODEL_AND_ASSUMPTIONS_OVERVIEW.pdf](MODEL_AND_ASSUMPTIONS_OVERVIEW.pdf)): Rezoned rail stations in 11 places, applied to Wisconsin: 1,318 homes (TOD logic flow · 6 steps)*

1. We took 115 rezonings near rail stations in 10 US cities (11 places, about 2003–2020): Philadelphia, Chicago, Seattle (2 places), Denver, New York, Salt Lake City, Saint Paul, Charlotte, Portland and Austin. From city parcel and permit records, we counted new homes on every lot within ¼ mile of 609 rezoned stations and 673 similar stations that were not rezoned.
2. For each place, we compared how much faster new homes were built near the rezoned stations than near the comparison stations, in the five years after the rezoning against the years before. That gives each place's effect in extra homes per 100 lot acres a year.
3. We averaged the 11 places equally, which gives 34.2 extra homes per 100 lot acres a year.
4. From the National Transit Map, we selected every active rail, streetcar and commuter rail stop inside Wisconsin. We merged stops within 150 m into 17 stations and summed the lot acres within ¼ mile of them from city and statewide parcel files: 770 lot acres.
5. Multiplying the average effect by that land over five years (34.2 × 770 ÷ 100 × 5) gives the central estimate of 1,318 extra homes over Years 1–5. That is about 891 in Milwaukee and 427 in Kenosha, and 1.1% of the 118,148 homes expected statewide under current law.
6. To set the projected range, we repeated steps 1–3 with 10,000 sets of placebo reform stations (stations that were never rezoned, treated as if they had been) and applied the spread of those placebo results to Wisconsin's land. That gives a projected range of 493–2,157 extra homes.
7. We spread the five-year total across Years 1–5 with a smooth S-shaped build-up, because it best predicted each place's yearly pattern when that place was left out. It gives 2.5%, 12.4%, 36.7%, 36.3% and 12.1% of the total by year. This shape was chosen after the measured build-up was seen, and its win depends on 3 of the 10 cities.

**Equation for Wisconsin.**

```latex
\text{extra} = e \times \frac{A}{100} \times 5
```

| Symbol | Meaning | Value |
| --- | --- | --- |
| e | Average gain in the 11 places: extra homes per 100 lot acres per year within ¼ mile | 34.21 |
| A | Wisconsin lot acres within ¼ mile of qualifying stations | 770 |
| 5 | Years | 5 |

Each place gets a share in proportion to its lot acres near stations.

**Range (fake-law test).** The range is the real result minus the 95th and the 5th percentiles of the 10,000 placebo results (step 6):

```latex
\text{range} = [\,e - 21.40,\ e + 21.79\,] \times \frac{A}{100} \times 5
```

The range is not widened, because it is built from placebo estimates, as for middle housing.

**Tests.**

| Test | Result |
| --- | --- |
| Fake-law test | 35 of 10,000 fake sets were as big as the real result. |
| Hold-out prediction | 7 of 10 cities fell inside the range built from the others. |
| Leave one place out | 972 to 1,576 homes, leaving each place out in turn. |
| Richer models | A test with 91 Census variables, and 8 methods on 12 local traits, never beat the plain average. |

### 4.6 Adding up to places and districts

Every result is computed for each of Wisconsin's 1,925 city, village and town pieces. A municipality is split where it crosses a county line. Pieces add up exactly to the 72 counties and the state. Districts get shares of each municipality's result, by where its single-family homes sat in 2020 census blocks (ADUs and middle housing) or by where its land near stations sits (TOD). Any part that cannot be placed is shown as a "not allocated" row, never dropped.

## 5. Limitations and known edge cases

The main limit is transfer: every reform effect is measured outside Wisconsin. The tests in section 4 check the transfer on places the method has not seen, but no test can check Wisconsin itself before a law passes.

### 5.1 Limits shared by every scenario

- **Permits are not completions.** Some permitted homes are never built. The count leaves out homes added without a permit.
- **Local figures are shares.** Place and district figures are shares of a statewide result. Only statewide totals were tested.
- **No crash or boom foreseen.** The ranges cover normal ups and downs, not a shock like 2008.
- **Small samples.** The reform tests rest on 6 states (ADUs), 4 states (middle housing) and 11 places (TOD). A correct 90% range will still miss some of them.
- **Laws are recent.** Most of the laws we learn from took effect in 2019–2025. Few have five full years of data.

### 5.2 Baseline

- **Milwaukee is likely undercounted by Census.** Census shows no apartment buildings in Milwaukee in 2020, 2023 and 2025. Milwaukee's own records suggest roughly 3,500 to 4,000 more homes over five years, about 3% of the state total. This is a rough development check, not a tested number. Massachusetts found the same kind of Census undercount (about 2,300 homes a year, 2013–2017).
- **The range missed the 2005–2008 run-up.** Every rule tested missed it.
- **The range was tested on state totals only.** Place and building-size ranges reuse the same multipliers, untested.

### 5.3 ADUs

- **No Midwest state has data after a statewide ADU law.** Every law state is coastal, mountain-west or New England. Iowa's first full year (2026) will be the first Midwest test.
- **The model missed California low.** It predicted 1.05 ADU permits per 1,000 single-family homes per year; California had 2.88 (post hoc check, first run 2 December 2026, rerun 14 December 2026). California's law is stronger than the modelled law, so this miss is expected in direction.
- **Oregon fell outside its hold-out range.** Four of the six hidden states were over-predicted.
- **Partial coverage.** Counts are scaled up by reporting share (coverage in 4.3), which assumes non-reporting towns permit at the same rate.
- **Overlap with the baseline.** Census permit counts may already include some of today's ADUs. We assume 42%, from a California regression (2018–2025); other methods give between none and about half, and the share differs by permit office. How Wisconsin permit offices report ADUs is unknown. Section 6.2 gives the effect of removing it.
- **What it cannot say.** It cannot say which local policies raise uptake. It cannot say how many permitted ADUs are finished or rented.
- **Edge case: very high-value villages.** 8 small areas (2,852 homes) sit further above Wisconsin's typical home value than any California place does above California's. Their value gap is capped. This moves homes between places, not the state total.

### 5.4 Middle housing

- **The evidence cannot yet tell.** The range crosses zero. Most of the range is above zero, but it includes a small fall.
- **The modelled law is broader than any tested.** The four laws allowed at most 4 homes per lot, often 2 or 3. The modelled law allows 6. No study measures what that difference adds.
- **5–6 unit buildings and townhouses are not counted.** Census puts 5–6 unit buildings in the 5+ group and files some townhouses as one-unit homes. Records that include townhouses are 1.5 to 3.2 times the Census 2–4 counts.
- **California is a package.** California's result includes its other 2022–2025 housing laws.
- **Open backdoors.** A housing shortage or other shock that starts the same year as a law, local reforms in comparison places on no list, and state housing funding programs could each move the result.

### 5.5 Transit-oriented development

- **Chosen land versus a mandate.** The 11 places chose their district land, often land builders already wanted. A state mandate makes every city act, on land it may pick less well, so it may do less.
- **Rail stations only.** Every studied place was a rail station. No studied place had bus rapid transit. The bus sensitivity applies the rail rate to bus stations, untested.
- **Districts, not citywide upzoning.** The effect describes districts covering under 30% of the land near stations. It does not describe broad citywide upzoning.
- **Rezoning plus parking relief.** 7 of the 11 districts had no parking minimums, 2 cut them partly and 2 kept them. The cases cannot separate the two.
- **Shift from nearby.** Next to the rezoned land, building did not drop in any of the 11 places. Counting every lot within 1 mile of the stations, the gain stays positive: 9.6 extra homes per 1,000 city homes over 5 years (90% range 1.5 to 22.1). In 6 of the 11 places, part of the ¼-mile gain is offset farther out. We cannot rule out moves from farther away in the region. Three wider tests were too coarse to tell (docs/tod/SHIFT\_TEST\_PLAN.md).
- **Local engagement.** A statewide law can pre-empt local zoning and go farther than the studied reforms. It will not match the effect of each city drawing its own map.
- **Concentration. **With rail stations only, the extra homes land in Milwaukee (891) and Kenosha (427). Madison gets none, because it has no rail stations.
- **Data gaps.** Green Bay has no current schedule. Milwaukee's schedule is from 2025.

### 5.6 Choices made after seeing results (post hoc)

These choices were made after some results were seen. The four that move a headline are listed here so readers can judge them. Every other dated choice, with its effect, is in docs/ASSUMPTIONS\_AND\_QUESTIONS.md.

| Date | Scenario | Choice | Effect |
| --- | --- | --- | --- |
| 2026-12-15 | ADUs | The 4.9% cut for ADUs built on vacant lots is moved from the main result to a sensitivity | 13,601 (8,674–21,328); was 13,076 (8,261–20,698) |
| 2026-12-14 | TOD | Main stations are rail, streetcar and Metra only; bus rapid transit becomes a sensitivity | About 1,318 (493–2,157) |
| 2026-11-10 | Middle housing | Year 1 timing set to the measured slow start (−21%) | Lines −482 / +1,570 / +4,515; flat timing −637 / +2,073 / +5,962 |
| 2026-11-06 | Middle housing | Measure (2–4 unit homes) and four states chosen after raw trends were seen | Disclosed in every headline |

## 6. Sensitivity notes

Each sensitivity changes one input or assumption and keeps the rest. Each is labelled by what it moves: the statewide result, only where the homes land, or only the current-law baseline. All figures are homes over Years 1–5 in Wisconsin.

### 6.1 Baseline

| Change | Result | Main result |
| --- | --: | --: |
| Pull the 3-year average toward the long-run rate | 126,207 homes | 118,148 |
| Raise places where ACS shows clearly more new homes than permits (tested, dropped) | +548 homes (+0.5%) | 118,148 |
| Fix Milwaukee with the city property file (tested, dropped; development only) | +5,852 homes | Census only |
| For comparison: homes Census counted in 2021–2025 | 117,405 homes | Not a forecast |

### 6.2 ADUs

| Change | Typical ADU permits | Moves |
| --- | --: | --- |
| Main result | 13,601 |  |
| Wisconsin acts like Oregon and Rhode Island | 11,152 | Statewide result |
| Wisconsin acts like California | 20,441 | Statewide result |
| Leave one law state out (range of results) | 9,012 to 14,467 | Statewide result |
| Subtract the ADUs Wisconsin permits today (uses Wisconsin permit data and coded rules) | 12,928 | Statewide result |
| Add the 5 city series back into the fit | 11,982 | Statewide result |
| Remove ADUs built on vacant lots (4.9%) | 13,076 | Statewide result |
| No ramp (full rate from Year 1) | 16,286 | Statewide result |
| No reporting-share correction | 11,796 | Statewide result |
| Washington's law years from enactment, not local compliance | 12,414 | Statewide result |
| California out of the common level | 12,433 | Statewide result |
| Maine's reporting share as a homes share (0.62) | 13,931 | Statewide result |
| No cap on the value gap | 13,601 | Where homes land only |
| Years 4–5 held at the Year 3 level (no step up after Year 3) | 12,318 | Statewide result |
| Years 3–5 held at the Year 2 level | 12,016 | Statewide result |
| Year 5 rises 6% above Year 4, as in California | 13,797 | Statewide result |
| Scale up for non-reporting towns in Maine, Massachusetts and Rhode Island only | 13,197 | Statewide result |
| Use a stricter correction for California’s ADUs on apartment properties | 12,928 | Statewide result |
| Put Madison on the path of similar cities in Washington and Oregon | 13,263 | Statewide result |
| Subtract the ADUs already in the all-housing baseline (42% of today’s) | 13,318 | Statewide result |
| Use the earlier coding of when each law began | 13,965 | Statewide result |
| Use one fixed count of homes for every year | 14,026 | Statewide result |
| Adjust for market heat before each state’s law | 14,538 | Statewide result |
| One rate for every place (no place facts) | 14,136 | Statewide result |
| Correct the range for the model’s average miss (range) | 7,854 to 17,607 | Statewide result |

**What moves the result most.** Uptake differs by state. The gap between "like Oregon and Rhode Island" and "like California" is 9,491 ADU permits. That is more than three times the largest data-side change (no ramp, +2,602).

**Outside check.** Pew (October 2026) found that big US cities with permissive ADU rules permitted 81 ADUs per 100,000 residents in 2025. Outside California the figure was 26. Our range is about 29 to 72 ADU permits per 100,000 Wisconsin residents a year. Pew studies big cities in one year, while our figure covers all of Wisconsin over a three-year build-up, so the comparison is indicative only.

### 6.3 Middle housing

| Change | Lower | Central | Upper |
| --- | --: | --: | --: |
| Main result: extra homes in 2–4 unit buildings | −482 | +1,570 | +4,515 |
| Flat timing (no Year 1 dip) | −637 | +2,073 | +5,962 |
| Year 1 dip: Oregon’s first year alone to no dip (central at each setting) |  | +1,515 to +1,658 |  |
| Leave one law state out: Oregon out to California out (central at each setting) |  | +788 to +1,984 |  |
| Main result plus 5–6 unit buildings (×1.2, a possibility, not a measured result) | −581 | +1,891 | +5,440 |
| Add an estimate for 5–6 unit buildings (extra only) | −99 | +322 | +925 |
| Side line: extra homes in 1–4 unit buildings | −9,654 | +3,867 | +15,799 |
| Side line: extra homes in buildings of all sizes | −12,567 | +7,516 | +28,411 |
| Years 4–5 dip to half the full rate (a possibility, not a measured result) | −355 | +1,155 | +3,323 |
| Years 4–5 drop to zero (a possibility, not a measured result) | −228 | +741 | +2,130 |

| Change to the four-state test | Result | Reading |
| --- | --- | --- |
| Oregon and California alone | +0.30 (−0.23 to +1.02) per 1,000 single-family homes per year | We do not know |
| Unmatched places matched nationally | +32% (−22% to +91%) | We do not know |
| Oregon before window 2015–2018 | +32% (−23% to +89%) | We do not know |
| Census filled-in columns, not reported-only | −6% (−46% to +25%) | We do not know |
| Count townhouses Census files as one-unit | Could raise the result 1.5 to 3 times | Not measured in the four states |

**What moves the result most.** The choice of state. Oregon alone gained +0.56 per 1,000 single-family homes per year, California +0.05. More years of data, and permit data that count 5–6 unit buildings separately, could narrow the range.

### 6.4 Transit-oriented development

| Change | Extra homes, Years 1–5 | Moves |
| --- | --: | --- |
| Main: rail, streetcar and Metra stations | 1,318 (493–2,157) |  |
| Add bus rapid transit stations (CONNECT 1, Rapid Route A) at the rail rate | 9,739 (3,646–15,941) | Statewide result |
| Scale the average up to a district on 15% of the lot acres | 1,638 | Statewide result |
| Make the district 10% or 25% of the lot acres, not 15% | 1,092 / 2,729 | Statewide result |
| Scale to 15%, leaving out one place at a time | 1,160 to 2,188 | Statewide result |
| Rezoned lots' own gain only (edge test) | 510 (294–746) | Statewide result |
| Edge test, leaving out one place at a time | About 200 to 630 | Statewide result |
| Leave one study place out (range of results) | 972 to 1,576 | Statewide result |
| Compare only with stations on lines of a similar age | 893 | Statewide result |
| Compare only stations on lines that were new at the time | 1,732 | Statewide result |
| Compare only new-line stations, minus growth already under way | 724 | Statewide result |
| Use a lot-by-lot model instead of the plain average | 106 | Statewide result |
| Leave out Kenosha’s Metra station | About 4 fewer homes | Statewide result |
| Other studies applied to Wisconsin: Auckland citywide upzoning; Los Angeles transit program; average US zoning loosening | 707; 7; 103 | Statewide result |
| Give all the homes to Milwaukee and Madison | Same total; Milwaukee gets all 1,318 | Where homes land only |
| Use the New York rezonings’ build-up, with or without a smoother Year 5 | Same total | Timing only |
| Three other near-station rules: rail and bus rapid transit within ½ mile; a bus every 20 minutes; every 15-minute bus stop out to ½ mile | No change to the law’s extra homes | Current-law count near stations only |

**What moves the result most.** The land the district covers. A district on more land adds more homes, but among the 11 places the gain per acre fell as districts grew, so bigger districts are less certain.

## 7. Intended users and appropriate use cases

The tool is built for Wisconsin state legislators and their staff. It also serves local officials, agency analysts and researchers who want to know how big a state law's effect could be, and how sure anyone can be.

### 7.1 Users

| User | What they need | Where the tool answers it |
| --- | --- | --- |
| State legislators | How many homes a law could add, and how sure we are | Summary tab: the projected range for each reform |
| Legislative staff and agency analysts | What drives the number and what changes it | Why and How sure tabs; this document |
| Local officials | Where the homes would go | Where tab: counties, cities, villages, towns, and Assembly and Senate districts |
| Researchers and other states | How to check or rebuild the numbers | The public repository; two commands rebuild the tool |

### 7.2 Good uses

- Comparing the likely size and direction of a reform with current law.
- Seeing how sure the evidence is, and whether a range is fully above zero.
- Seeing which inputs move a result most.
- Seeing roughly where in the state the extra homes would go.
- Rebuilding the estimate for another state. The law effects carry over. Only that state's Census permits, homes and land near stations change.

### 7.3 Uses to avoid

- Forecasting a single lot, project or neighborhood.
- Setting local housing targets from the place shares.
- Adding the three reforms together. They are separate laws, counted against different baselines.
- Ranking the reforms by their numbers. Each counts different homes. We rank them instead by how sure we are that the law itself causes its modeled effect, and then by size: ADUs first; then TOD, smaller but with high confidence that its homes are extra to the baseline; then middle housing, because its projected range includes zero.
- Judging rents, prices, displacement, traffic or transit ridership.
- Forecasting past Year 5, or through a housing crash or boom.

### 7.4 How to read a range

- A range fully above zero means the law adds homes, on the evidence we have.
- A range that crosses zero means "we do not know". It is not "no effect". The same reading rule was fixed before every test, with the same bar for a rise and a fall.
- Our goal is a range that catches the right answer 9 times out of 10. Section 4.1 shows how close each range came in tests.

## 8. References

**Tool and code**

- [Live tool](https://mroconnell.github.io/housing-challenge-starter-missingmiddleware/)
- [Public repository](https://github.com/mroconnell/housing-challenge-starter-missingmiddleware). Apache-2.0 licence.

**Repository documents behind each section**

| Topic | Document |
| --- | --- |
| Every dataset, licence and access date | `docs/DATA_PROVENANCE.md` |
| Dated decisions and their reasons | `docs/ASSUMPTIONS_AND_QUESTIONS.md` |
| AI tools and models used | `docs/DISCLOSURES.md` |
| Baseline | `docs/shared/HOUSING_BASELINE.md`; `docs/shared/BASELINE_BAKEOFF_RESULTS.md` |
| ADUs | `docs/adu/SEVEN_STATES_RERUN_PLAN.md`; `docs/adu/SEVEN_STATES_RERUN_RESULTS.md`; `docs/adu/SCRIPTED_FETCH_RESULTS.md`; `docs/adu/LAW_DATE_SOURCES.md` |
| Middle housing | `docs/middle/TEST_PLAN_LOCKED.md`; `docs/middle/TEST1_RESULTS.md`; `docs/middle/WISCONSIN_PLAN_LOCKED.md`; `docs/middle/HOLDOUT_CHECK.md` |
| TOD | `docs/tod/MODEL_AND_ASSUMPTIONS_TOD.md`; `docs/tod/STUDY_SET_RUN_2026-12-11.md`; `docs/tod/FAKE_STOPS_PLAN.md`; `docs/tod/SHIFT_TEST_PLAN.md` |
| Parking (studied, not modelled) | `docs/parking/PARKING_STUDIED_NOT_MODELLED.md` |
| Independent audit reviews | `docs/audit/` |

**Published research cited**

*Methods and data definitions*

- Abadie, A., Diamond, A., and Hainmueller, J. (2010). "Synthetic Control Methods for Comparative Case Studies." *Journal of the American Statistical Association* 105(490), 493–505. https://doi.org/10.1198/jasa.2009.ap08746
- Diamond, R., and McQuade, T. (2019). "Who Wants Affordable Housing in Their Backyard?" *Journal of Political Economy* 127(3), 1063–1117.
- Guerra, E., Cervero, R., and Tischler, D. (2012). "Half-Mile Circle: Does It Best Represent Transit Station Catchments?" *Transportation Research Record* 2276, 101–109. https://doi.org/10.3141/2276-12
- U.S. Census Bureau. "Building Permits Survey: Methodology." https://www.census.gov/construction/bps/methodology.html
- Devine, J., and Coleman, C. (2003). “People Might Move but Housing Units Don’t: An Evaluation of the State and County Housing Unit Estimates.” U.S. Census Bureau, Population Division Working Paper 71. https://www.census.gov/library/working-papers/2003/demo/POP-twps0071.html
- U.S. Census Bureau (2025). “American Community Survey Accuracy of the Data (2025),” Housing Unit Post-Stratification Factor. https://www2.census.gov/programs-surveys/acs/tech\_docs/accuracy/ACS\_Accuracy\_of\_Data\_2025.pdf

*Accessory dwelling units*

- Horowitz, A., Staveski, A., and Rodnyansky, S. (2026). "Accessory Dwelling Units Can Meaningfully Boost Housing Supply." The Pew Charitable Trusts, 21 October. https://www.pew.org/en/research-and-analysis/reports/2026/10/accessory-dwelling-units-can-meaningfully-boost-housing-supply
- Hamilton, E., and Peterson, K. (2025, August). "A Taxonomy of State Accessory Dwelling Unit Laws, 2025." Policy brief, Mercatus Center at George Mason University. https://www.mercatus.org/research/policy-briefs/taxonomy-state-accessory-dwelling-unit-laws-2025
- Jo, N., Vallebueno, A., Ouyang, D., and Ho, D. E. (2025). “Not (Officially) in My Backyard: Characterizing Informal Accessory Dwelling Units and Informing Housing Policy with Remote Sensing.” *Journal of the American Planning Association* 91(1), 30–45. https://doi.org/10.1080/01944363.2024.2345730
- Marantz, N., Elmendorf, C., and Kim, Y. (2023). "Evaluating California's Accessory Dwelling Unit Reforms." *Cityscape* 25(2).
- Chapple, K., et al. (2020). "ADU Scorecard: Interim Report." UC Berkeley Center for Community Innovation.
- Gray, M. N. (2024). "California ADU Reform: A Retrospective." California YIMBY. https://cayimby.org/wp-content/uploads/2024/01/CAY-ADU\_Report-2024-v4.pdf
- Boston Indicators (2026). "ADUs Turn One." https://www.bostonindicators.org/-/media/indicators/boston-indicators-reports/report-files/2026/adus-turn-one.pdf
- Wisconsin Policy Forum (2023). "Building Blocks." https://wispolicyforum.org/wp-content/uploads/2023/07/BuildingBlocks\_FullReport.pdf

*Middle housing and upzoning*

- Greenaway-McGrevy, R., and Phillips, P. C. B. (2023). "The impact of upzoning on housing construction in Auckland." *Journal of Urban Economics* 136, 103555. https://doi.org/10.1016/j.jue.2023.103555
- Greenaway-McGrevy, R. (2025). "Can zoning reform increase housing construction? Evidence from Auckland." Economic Policy Centre Working Paper 017, University of Auckland.
- Maltman, M., and Greenaway-McGrevy, R. (2025). "Going it alone: The impact of upzoning on housing construction in Lower Hutt." *Journal of Housing Economics* 67, 102032. https://doi.org/10.1016/j.jhe.2024.102032
- Bhatt, I. (2023). “Yes, Literally, In My Backyard: The Effect of ‘Gently’ Upzoning Single-Family Neighborhoods.” M-RCBG Associate Working Paper No. 203, Harvard Kennedy School. https://www.hks.harvard.edu/centers/mrcbg/publications/awp/awp203
- Büchler, S., and Lutz, E. (2024). "Making housing affordable? The local effects of relaxing land-use regulation." *Journal of Urban Economics* 143, 103689. https://doi.org/10.1016/j.jue.2024.103689
- Anagol, S., Ferreira, F., and Rexer, J. (2026). "Estimating the Economic Value of Zoning Reform." *American Economic Journal: Economic Policy* 18(3), 235–274. https://doi.org/10.1257/pol.20230542
- Kuhlmann, D. (2021). "Upzoning and Single-Family Housing Prices." *Journal of the American Planning Association* 87(3), 383–395. https://doi.org/10.1080/01944363.2020.1852101
- Metcalf, B., Garcia, D., Carlton, I., and Macfarlane, K. (2021). "Will Allowing Duplexes and Lot Splits on Parcels Zoned for Single-Family Create New Homes?" Terner Center for Housing Innovation. https://ternercenter.berkeley.edu/wp-content/uploads/2021/07/SB-9-Brief-July-2021-Final.pdf
- Stacy, C., Davis, C., Freemark, Y. S., Lo, L., MacDonald, G., Zheng, V., and Pendall, R. (2023). "Land-use reforms and housing costs: Does allowing for increased density lead to greater affordability?" *Urban Studies* 60(14), 2919–2940. https://doi.org/10.1177/00420980231159500
- Peter, T., Tracy, J., Pinto, E., and Baker, A. (2026). "A Critique of an Urban Studies Article on the Housing Supply Impact of Land Use Reforms." *Econ Journal Watch* 23(1), 88–135. Reply by Stacy, Freemark and Lo, 135–138.
- The Pew Charitable Trusts (2025). "State Legislatures Make Bipartisan Breakthroughs on Policies That Promote Housing." 15 September.

*Transit-oriented development*

- Kestelman, S. (2025). "Effects of Transit-Oriented Incentive Programs: Evidence from Los Angeles." Harvard Joint Center for Housing Studies working paper, December. https://www.jchs.harvard.edu/research-areas/working-papers/effects-transit-oriented-incentive-programs-evidence-los-angeles. Also chapter 1 of *Essays on Housing Policy*, Harvard PhD dissertation. https://dash.harvard.edu/handle/1/42719786
- Freemark, Y. (2020). "Upzoning Chicago: Impacts of a Zoning Reform on Property Values and Housing Construction." *Urban Affairs Review* 56(3), 758–789. https://doi.org/10.1177/1078087418824672
- Freemark, Y. (2023). "Zoning change: Upzonings, downzonings, and their impacts on residential construction, housing costs, and neighborhood demographics." *Journal of Planning Literature* 38(4). https://doi.org/10.1177/08854122231166961
- Liao, H.-L. (2026). "The effect of rezoning on local housing supply and demand: Evidence from New York City." *Regional Science and Urban Economics* 117, 104188. https://doi.org/10.1016/j.regsciurbeco.2025.104188
- Su, Y., Curran-Groome, W., and Freemark, Y. (2026). "How Big Upzonings Affect Housing Supply." Urban Institute. https://www.urban.org/research/publication/how-big-upzonings-affect-housing-supply
- Dong, H. (2024). "Exploring the Impacts of Zoning and Upzoning on Housing Development." *Journal of Planning Education and Research* 44(1), 403–415. https://doi.org/10.1177/0739456X21990728
- Gabbe, C. J., Kevane, M., and Sundstrom, W. A. (2021). "The effects of an 'urban village' planning and zoning strategy in San Jose, California." *Regional Science and Urban Economics* 88, 103648. https://doi.org/10.1016/j.regsciurbeco.2021.103648
- Greenaway-McGrevy, R., and Jones, J. A. (2025). "Can zoning reform change urban development patterns? Evidence from Auckland." *Urban Studies* 62(12), 2415–2435. https://doi.org/10.1177/00420980241311521
- Limb, M., and Murray, C. K. (2023). "We zoned for density and got higher house prices." *Urban Policy and Research* 41(2). https://doi.org/10.1080/08111146.2022.2124966
- Manville, M., Gray, M. N., Phillips, S., and Monkkonen, P. (2023). "Does Discretion Delay Development?" *Journal of the American Planning Association* 89(3), 336–347.
- Thill, J.-C., et al. (2023). "Economic Impacts of Transit Investments, Part II." NCDOT Research Project RP 2020-37.

*Parking (studied, not modelled)*

- Lee, A., Millard-Ball, A., and Manville, M. (2026). "State Preemption in Theory and Practice: The Case of Parking Requirements." *Urban Affairs Review* 62(4), 1165–1195. https://doi.org/10.1177/10780874251385240
- Manville, M., and Smith, M. (2022). "AB 2097 Will Not Undermine the State Density Bonus or the Los Angeles Transit Oriented Communities Program." UCLA Luskin and USC Price letter, 29 August.
- Manville, M. (2013). "Parking Requirements as a Barrier to Housing Development: Regulation and Reform in Los Angeles." *Journal of the American Planning Association* 79(1).
- Hess, D. B., and Rehler, J. (2021). "Minus Minimums: Development Response to the Removal of Minimum Parking Requirements in Buffalo (NY)." *Journal of the American Planning Association* 87(3), 396–408. https://doi.org/10.1080/01944363.2020.1864225

*Laws.* The date each studied law took effect in the model, with its source, is in one table per reform: `reference/statewide_states_laws.csv` (ADUs; sources in `docs/adu/LAW_DATE_SOURCES.md`), `reference/middle_law_dates.csv` (middle housing: Oregon HB 2001, California SB 9, Maine LD 2003, Vermont Act 47) and `reference/tod_reform_dates.csv` (TOD study places; sources in `docs/tod/TOD_LAW_DATES_SOURCES.md`).

**Data publishers** are listed in section 3.1, with full URLs in `docs/DATA_PROVENANCE.md`.
