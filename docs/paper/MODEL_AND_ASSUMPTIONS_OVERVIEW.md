# Model and Assumptions Overview

Missing Middleware's Wisconsin housing reform tool · Dec 14, 2026 · Ryan William O'Connell

## 1. Purpose and scope

Missing Middleware estimates how many extra homes three state housing reforms would add in Wisconsin over five years, compared with current law.

The tool shows each result as a projected range, not a single number. Our goal for every range is to catch the right answer 9 times out of 10 so that legislators are informed about the impact of these benchmark policies.

Each range is built and tested in its own way, and section 4.1 names each one and how often it held. It also explains where each number comes from and identifies limits of the tool.

### 1.1 The questions

If Wisconsin adopts different housing reforms, how many additional homes will be produced statewide over five years?

We aim to predict statewide housing production under current law (the baseline) and under three benchmark reforms, over a five-year horizon. For each reform, we try to establish four things:

1. how housing permits change relative to the baseline;
2. what drives the differences;
3. how sensitive results are to key inputs and assumptions;
4. what the model cannot tell policymakers.

### 1.2 Results at a glance

| Scenario | What is counted | Projected range, Years 1–5 | Central figure |
| --- | --- | --- | --: |
| Baseline (current law) | All homes in issued building permits | 53,834 to 208,537 homes | 118,148 homes |
| ADUs | ADU permits the law produces | 8,674 to 21,328 ADU permits | 13,601 ADU permits |
| Middle housing | Extra homes in 2–4 unit buildings | −482 to +4,515 homes in 2-4 unit buildings | +1,570 homes in 2-4 unit buildings |
| Transit-oriented density (TOD) | Extra homes near qualifying rail stations | 493 to 2,157 homes | 1,318 homes |

### 1.3 Scope

| Item | Choice |
| --- | --- |
| State | Wisconsin |
| Time | Years 1–5. The law takes effect on 1 January of Year 1. We estimate whether each reform is best portrayed as a flat annual production increase or if there is a noticeable phasing effect like a ramp-up or a taper after initial adoption. |
| Outcome | Homes in issued building permits, counted on the date the permit is issued. |
| Area | The whole state. In some of the scenarios, results are also split across 1,925 cities, villages and towns, 72 counties, 99 Assembly districts and 33 Senate districts. |
| Reforms modeled | ADUs, middle housing, and transit-oriented density |
| Benchmark reform | A benchmark reform is one simple statewide version of a reform. It is defined the same way in every state, so results can be compared across reforms and across states. It is not a specific bill. The ADU benchmark lets every lot with a single-family home add one ADU of up to at least 600 sq ft, with no extra parking. The middle housing benchmark allows 2–6 homes, up to 3 stories, on every parcel now limited to one house. The TOD benchmark creates by-right apartment districts on over 15% of the lot acres within ¼ mile of qualifying rail, streetcar and commuter rail stations, up to 85 ft (7 stories), with no parking minimums. |

### 1.4 Why building permits

We chose homes in issued building permits for three reasons.

1. Permits come early in the building process. So even recent reforms give us more years of data.
2. Permit data exist in every state. The Census Building Permits Survey covers every state, by place, by year and by building size.
3. Our models need all three of those cuts: place, year and building size.

Building permits match closely with ACS household data on realized production numbers, and they are frequently used by legislators and staffers to track progress for housing reform.

### 1.5 What the tool avoids

- It does not forecast development costs,  occupancy rates, rents, prices, displacement, traffic or transit ridership.
- It does not forecast any single lot or project. Local figures are shares of a statewide result, not local forecasts.
- It does not forecast effects after Year 5.

## 2. Core assumptions and their rationale

At the heart of this project, we hold a core assumption that Wisconsin will respond to each law like other real places we have studied with similar reforms. By studying real reforms around the country, we can offer a projected range of additional homes each reform is likely to produce.

Beyond that, we hone in on a different subset of building permits for each scenario, and we assume that the incremental increase in this permit type does not draw production away from the baseline which contains all permit types. For example, we have evidence that statewide ADU reform leads to increased ADU production and we assume that this is not coming at the cost of other home permits.

When possible, we test our predicted ranges on places that have already adopted the reform policy, leaving that place out of the model and then seeing if we can accurately predict the effect the reform had in that held out place. When possible, we compare places that have not reformed to see how much of the development could be attributed to chance.

We also make a number of assumptions to apply these predictions to Wisconsin, each of which is described and justified below. They all sit inside one shared frame: a five-year horizon and one clearly defined housing outcome, which for us is homes in issued building permits.

### 2.1 Assumptions shared by every scenario

The tables below give each assumption in short form. The companion [Assumptions Detail](https://claude.ai/artifact/4UiA2j2UMnwDEf5MMQUFnM) document gives the full choice, rationale and source for every row.

| Assumption | Type | Choice | Rationale | Source |
| --- | --- | --- | --- | --- |
| Recent permit pace continues. | Economic | Years 1–5 look like 2023–2025. | Our range caught the real total in 88.3% of 600 past state checks, and 12 of 12 in Wisconsin. | 4.2 |
| Results are ranges, not points. | Method | Each range aims to catch the real answer 9 times in 10. | Ranges can be tested on real places. | 4.1 |
| Wisconsin responds to TOD and middle housing laws like the studied places. | Behavioral | Effects measured in law places are scaled to Wisconsin's homes or land. | Each range covers 90% of the fake effects from places with no law. | 4.4, 4.5 |
| Wisconsin responds to an ADU law like the 7 law states. | Behavioral | The 7 states' rate is applied to Wisconsin's single-family homes. | 5 of 6 hidden states landed inside their range. | 4.3 |
| Reform homes add to the baseline. | Economic | Nothing is taken from other permits. | Side checks found no clear drop elsewhere. | 4.4, 4.5, 6 |
| Every law starts on 1 January of Year 1. | Method | One start date for all reforms. | One date keeps reforms comparable. | None |
| Each reform keeps its own timing. | Behavioral | Timing is measured for each reform. | A shared made-up ramp would hide real differences. | 2.3–2.5 |
| Ranges have no zero floor. | Method | A range may go below zero. | A floor would have no evidence behind it. | 4.1 |
| A simple model is kept unless beaten. | Method | A richer model must predict hidden places better. | Models with 91 to about 125 variables did not win. | 4 |
| Only scripted, permitted data are used. | Method | Every input is downloaded by script from a source whose terms allow use. | Anyone can rebuild every number. | 3 |

### 2.2 Baseline assumptions

| Assumption | Type | Choice | Rationale | Source |
| --- | --- | --- | --- | --- |
| Permits continue at the recent average. | Economic | 2023–2025 yearly average × 5, with no trend. | This rule ranked 3rd of 9 in a 51-area test. The 1st won only on the post-2008 rebound, and the 2nd was better by a gap within chance. | 4.2 |
| Census counts are used as published. | Method | No adjustments. | This works in every state. Two tested adjustments were dropped. | 6.1 |
| The range comes from past misses. | Economic | Central × 0.456 to × 1.765. | This caught 88.3% of 600 past checks. | 4.2 |
| The baseline includes most homes the reforms target. | Method | No ADUs are added. | Each reform's count then adds to the baseline. | 2.3 |
| Places and building sizes keep recent shares. | Land use | Shares from 2023–2025 permits. | They always add up to the state total. | 4.2 |

### 2.3 ADU assumptions

| Assumption | Type | Choice | Rationale | Source |
| --- | --- | --- | --- | --- |
| The law covers every single-family lot. | Land use | 1,839,569 homes. | ADUs are allowed on every such lot. | ACS |
| Rates are learned from single-family lots. | Method | California ADUs are limited to single-family lots; other states are used as published. | Only California has lot-level data. | 4.3 |
| The range comes from hold-out misses. | Method | Central ÷ 1.57 to × 1.57. | The typical miss was about 25%, widened for a 6-state sample. | 4.3 |
| 42% of ADUs appear in Census permits. | Method | A judgment call, used only in a sensitivity (13,318). | Other methods give 0% to about 50%. | 6.2 |
| Home value, income and home count set the response. | Economic | They move Wisconsin from 14,136 to 13,601. | They cut the hold-out miss by about a quarter. | 4.3 |
| Wisconsin responds like the 7 law states. | Behavioral | One pooled model of CA, WA, OR, MA, ME, RI and UT. | 5 of 6 hidden states landed inside their range. | 4.3 |
| Home values are capped at what the model has seen. | Economic | Capped at California's highest. | This moves homes between places, not the state total. | 4.3 |
| ADUs build up over three years. | Behavioral | 60%, 77%, 80%, then 100%. | Measured in the law states. | 4.3 |
| Partly covered states stand for the whole state. | Method | Rates per 1,000 homes in covered places. | Only reporting towns publish counts. | 3.1 |
| Law strength follows published research. | Land use | CA stronger; WA, OR, MA, ME at benchmark; RI, UT weaker; all kept. | Pew 2026 and Mercatus 2025 rate them this way. | 4.3 |
| Uptake levels off after Year 4. | Behavioral | Years 4 and 5 both use the model’s “4 or more years since the law” level. No further rise is assumed. | This keeps the model on years seen in the studied states. Only CA (Years 4–6) and UT (Year 4) reach that level, so Years 4–5 lean on CA. CA rose about 6% from Year 4 to Year 5. Sensitivities are in 6.2. | 4.3, 6.2 |

### 2.4 Middle housing assumptions

| Assumption | Type | Choice | Rationale | Source |
| --- | --- | --- | --- | --- |
| The law covers every single-family lot. | Land use | 1,839,569 homes. | Every such lot is eligible. | ACS |
| Extra homes are counted in 2–4 unit permits. | Method | Census 2–4 unit buildings. | Census counts these in every state. | 4.4 |
| Townhomes and 5–6 unit buildings are left out. | Method | Shown only as a comparison line. | Census cannot separate them, so the main count is likely low. | 6.3 |
| The studied rate holds in Wisconsin. | Behavioral | +0.23 per 1,000 single-family homes a year (−0.07 to +0.65). | Measured in 4 law states. | 4.4 |
| Middle homes do not replace other homes. | Economic | Nothing is subtracted. | No drop was seen in other sizes, though the data are noisy. | 4.4 |
| The first year is slow. | Behavioral | Year 1 = −21% of full size, then 100%. | This is the average first year in 3 states (post hoc). | 4.4 |
| Years 2–5 stay at the average rate seen so far. This is a large assumption. | Behavioral | Held level. No later ramp-up or dip is assumed. | No law state has a Year 5 yet, and only OR and CA have a Year 4. Census permits for 2026, due spring 2027, add Year 5 for OR and CA and Year 4 for VT. Sensitivities are in 6.3. | 4.4, 6.3 |

### 2.5 TOD assumptions

| Assumption | Type | Choice | Rationale | Source |
| --- | --- | --- | --- | --- |
| Each city zones a district on over 15% of station land. | Land use | By-right, 85 ft, no parking minimums, within ¼ mile. | Studied places zoned about 12% of lots and 18% of acres. | 4.5 |
| Only rail stations qualify. | Land use | The Hop, Kenosha streetcar and Kenosha Metra: 17 stations. | Every studied place was rail. | 4.5 |
| Distance runs from station centre to lot centre. | Method | Stop points within 150 m form one station. | The same rule is used in every place. | 4.5 |
| Bus rapid transit is a sensitivity only. | Land use | About 9,739 homes (3,646 to 15,941). | No studied place had bus rapid transit. | 6.4 |
| Wisconsin responds like the 11 study places. | Behavioral | Reform stops vs comparison stops, before and after. | Each pair shares a city, market and years. | 4.5 |
| Smaller cities respond like the average. | Behavioral | 34.21 extra homes per 100 lot acres a year. | City size did not improve predictions. | 4.5 |
| Extra homes are spread by lot acres. | Land use | Each area gets its share of ¼-mile lot acres. | The rate was measured on all ¼-mile land. | 4.5 |
| The effect includes parking relief. | Land use | 7 of 11 places also cut parking minimums. | The cases cannot separate the two. | 4.5 |
| Homes follow an S-curve over Years 1–5. | Behavioral | 2.5%, 12.4%, 36.7%, 36.3%, 12.1%. | It fit hidden places' timing best (post hoc). | 4.5 |
| Kenosha's Metra station counts as rail. | Behavioral | It adds about 4 homes beyond the streetcar. | Kenosha controls the zoning, and Chicago's ordinance covers Metra. | 4.5 |
| No year is guessed. | Method | All 5 years after each rezoning are measured. | The latest study rezonings date from 2019–2020, so every place has 5 after-years. | 4.5 |

## 3. Data sources and data cleaning steps

When possible, we use national data sets that work the same way for as many states and places as possible: the Census Building Permits Survey, the American Community Survey (ACS), TIGER/Line boundaries and the National Transit Map.

The ADU scenario adds ADU counts published by 7 state agencies: California HCD (its Annual Progress Report dashboard, plus earlier HCD data published by BuildinganADU for 2012–2019), Washington OFM, Oregon DLCD, Massachusetts EOHLC, Maine MOCA, Rhode Island EOH and Utah DWS.

The TOD scenario fetches 85 public datasets by script from city, county, state and federal sites (inventory of 14 December 2026; the one exception, a county PDF, has since been dropped). For 7 of the 11 study places, dated and locked copies are saved in case the live sites change how the data can be fetched. The other 4 places' terms do not allow a saved copy, so they are always fetched live.

We checked the terms of every dataset. The tool fetches each one automatically from its authoritative source, with no manual steps in any tool number. For each dataset, we record the source, version, access date, licence, cleaning steps and limitations.

Every input that feeds a tool number is downloaded by a script in the repository. Each download records its URL, date, size and SHA-256 checksum. Raw files are not committed, except saved fallback copies in reference/rehosted/ for sources whose terms allow it. Only aggregate tables are published in reference/. The table below summarizes each dataset and how we prepared it. Full source, version, access date, licence and limitations for every dataset are in [DATA\_PROVENANCE.md](https://github.com/mroconnell/housing-challenge-starter-missingmiddleware/blob/main/docs/DATA_PROVENANCE.md).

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
5. **Licences.** Our code is released under the Apache-2.0 licence. Every library it depends on uses an Apache-2.0, MIT or BSD licence.

### 3.3 Data used only in development

These were used to check or calibrate during development. They are not inputs to any tool number.

| Data | Use | Why not in the tool |
| --- | --- | --- |
| Milwaukee building permits and Master Property file | Checked the Census baseline for Milwaukee | City data that no other state can repeat the same way |
| 11 Wisconsin city permit files and 37 coded local ADU rules | The "minus today's ADUs" sensitivity | Sensitivity only. Most Wisconsin city sites state no reuse terms. |
| Pew (October 2026) and Mercatus (2025) | Law-strength labels; outside check on ADU rates | Pew's counts come from purchased ATTOM data, so we cite findings and do not use the data. |
| AI-made lot labels (TOD, November 2026) | Agreement test against scripted rules | Not repeatable, so dev-only behind a switch |

## 4. Methodological approach

We chose a simple, explainable method over forecasting complexity, because clear, honest, policy-relevant insight matters more than an arbitrarily precise forecast. For every reform, we show the likely direction, size, uncertainty and drivers of the effect. For transit-oriented density, we also define "major transit stop" and justify our distance threshold.

We learn each reform's effect from real places, test it on places the method has not seen, then apply it to Wisconsin. The same five steps run for every reform.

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

We do not model reforms as changes to the all-homes baseline. The baseline range is 3.9 times as wide at the top as at the bottom, so a reform with the potential to add 10,000 homes is still smaller than the baseline's own uncertainty.

Instead, counting specific subsets of permits, comparing with similar places, and testing against fake laws is how each reform model reaches a useful projected range.

**How each range is built.** Every range shares one goal: to catch the right answer 9 times out of 10. The four ranges reach for that goal in different ways, so each has its own label.

| Scenario | Range label | How it is built | How often it held in tests |
| --- | --- | --- | --- |
| Baseline | 90% prediction interval | Replays the forecast rule on every state's past five-year totals | 88.3% of 600 checks in other states (2009–2020); 12 of 12 in Wisconsin |
| ADUs | 90% hold-out range | Sized from the misses when each law state is hidden and predicted from the others | 5 of 6 states (83%). Too few states to confirm 90%. |
| Middle housing | 90% effect interval from fake law states | The spread of the same method run on 10,000 sets of fake law states, placed around the measured effect | 4 of 4 states, each against a range sized for one state. A weak check: 4 of 4 happens about 2 times in 3 even when a range is exactly right. |
| TOD | 90% effect interval from fake reform stations | The spread of the same method run on 10,000 sets of fake reform stations, placed around the measured effect | 7 of 10 cities (70%) in a hold-out check |

### 4.2 Baseline

**Scenario definition.** The baseline is the number of new homes Wisconsin would permit in Years 1–5 if current law and recent market conditions stay as they are. It counts every home in a building permit as the U.S. Census Bureau reports it ("housing units authorized"), for all building sizes from single-family houses to large apartment buildings. Every reform scenario is measured as homes added to, or taken away from, this number.

**Logic flow.**

*Diagram: Wisconsin's recent permit pace sets the baseline: 118,148 homes (baseline logic flow · 5 steps)*

The numbered steps below give each box in full.

1. A script downloads the Census Building Permits Survey state files for 1990–2025. The output is homes permitted each year for every state and DC, split by building size (1 unit, 2 units, 3–4 units, 5 or more units).
2. From those files, we take Wisconsin's three most recent years, as published and with no edits: 21,494 homes in 2023, 23,826 in 2024 and 25,569 in 2025, or 70,889 homes over three years.
3. We average those three years to get Wisconsin's current yearly pace: 23,630 homes a year.
4. We multiply that yearly pace by five to get the central five-year estimate: 118,148 homes. In a test of 9 rules locked before results (51 states × 21 start years), this rule ranked third. The rule that scored best got almost all of its gain from the recovery after 2008. The second, regional pooling, was better by about 1%, a gap within chance. So we kept the simpler rule.
5. To size the range, we replay the same rule for all 50 states and DC for every start year from 1992 to 2020, and compare each forecast with the homes actually permitted in the five years that followed. The output is the spread of the actual-to-forecast ratios.
6. We pick the narrowest pair of ratios that holds the actual result 90% of the time when each state is left out of its own test: a low multiplier of 0.456 and a high multiplier of 1.765.
7. Applying those multipliers to the central estimate gives the range: 53,834 to 208,537 homes. On forecasts made 2009–2020, it held for 88.3% of 600 state checks and 12 of 12 Wisconsin checks. It does not cover a crash like 2008, which no tested rule foresaw.
8. For the town and county views, we give each Census place its own 3-year average and scale those by building size. The places plus the Census "unallocated" row add up exactly to the 118,148 state total.

| Part | Baseline |
| --- | --- |
| Places studied | 51 states (50 states and DC), used to test the forecast rule and build its range. The rule is then applied to Wisconsin and split to its 72 counties and 1,925 cities, villages and towns. |
| Data collection | The statewide baseline comes from the Census Building Permits Survey. Its files are fetched by script today. 0 are rehosted as fallbacks. 0 are kept from rehosting by their terms: all are public domain. Census numbers are used as published, with no adjustments. |
| Modeling and testing | The baseline is the average homes permitted per year in the last 3 years, held flat for 5 years. The range is a 90% prediction interval, set wide enough to catch the real five-year total 9 out of 10 times. In a replay of 600 past forecasts in other states (start years 2009–2020), 88.3% fell inside the range. Wisconsin's own replays were 12 of 12 inside. |
| How we apply it to Wisconsin | Wisconsin permits 53,834 to 208,537 homes over Years 1–5 under current law (central 118,148, about 23,600 a year). These are all homes, not extra homes: each reform adds to this. |

**Details.**

**Equation.** For Wisconsin, with P(y) the homes permitted in calendar year y:

```latex
B = 5 \times \frac{P_{2023} + P_{2024} + P_{2025}}{3}
```

```latex
B_{low} = 0.4556 \times B, \qquad B_{high} = 1.7650 \times B
```

Wisconsin's 2023–2025 average is 23,630 homes a year. So B = 118,148 homes, with a range of 53,834 to 208,537 homes over Years 1–5.

**How the rule was chosen.** A test locked before results compared 9 rules. Each rule forecast five-year totals for 51 states from 21 start years (2000–2020), using only data available at the time. The score was the typical miss of the five-year total, on the log scale (lower is better).

| Rule | Score |
| --- | --: |
| Flat 3-year average (chosen) | 0.336 |
| Regional pooling | 0.332 |
| 3-year average pulled toward the long-run rate | 0.324 |
| Flat 5-, 7- or 10-year average | 0.366 to 0.390 |
| Long-run rate per existing home | 0.401 |
| Trend lines | 0.398 and worse |

The flat rule ranked third of 9. The "pulled toward the long-run rate" rule scored 3.7% better, but almost all of that gain came from one episode, the recovery after 2008. Regional pooling scored about 1% better (0.332 against 0.336), a gap within chance. So the simpler flat rule was kept.

**How the range was built.** We replayed the 3-year rule for every state and every start year, 1992–2020, and compared each forecast with what was permitted. The two cut-points are the narrowest pair that holds 90% of outcomes when each state is left out in turn.

**Tests.**

| Test | Result |
| --- | --- |
| Hold-out: each state's range built without that state, forecasts made 2009–2020 | 88.3% of 600 checks in the other 50 states; 12 of 12 in Wisconsin |
| Fake-law test | Not applicable: the baseline models current law. |

**Places.** Each place gets its share of 2023–2025 Census permits. The building-size split follows the same shares: 62,915 homes in 1-unit buildings, 7,780 in 2-unit, 642 in 3–4 unit and 46,812 in 5+ unit buildings.

### 4.3 ADUs

**Scenario definition.** The benchmark law lets every lot with a single-family home in Wisconsin add one ADU of up to at least 600 sq ft, with no extra parking. It applies in all 1,925 cities, villages and towns.

**Logic flow.**

*Diagram: Seven law states' ADU rates, applied to Wisconsin: 13,601 permits (ADU logic flow · 6 steps)*

The numbered steps below give each box in full.

1. We take Wisconsin's 1,839,569 one-unit detached homes (Census ACS 2020–2024, table B25024) in its 1,925 cities, villages and towns, with each place's median home value, median household income and number of homes. This is the base every rate is applied to.
2. We fetch ADU permit counts by script for the 7 states with a statewide ADU law and usable counts: California, Washington, Oregon, Rhode Island, Massachusetts, Maine and Utah. We divide each count by its reporting share and by that year's single-family homes. That gives 2,677 rows of ADU permits per 1,000 single-family homes per year.
3. From California's places, the model learns how the rate changes with home value, income and number of homes, and how it builds up in the years after a law: 60%, 77% and 80% of the full effect in Years 1–3, then 100% in Years 4 and 5.
4. Across the 7 states, the model estimates a common level for a typical place once the law has been in force for 4 or more years: about 1.49 ADU permits per 1,000 single-family homes per year.
5. Applying that level to Wisconsin's own mix of home values, incomes and sizes gives a statewide full-strength rate of 1.771 ADU permits per 1,000 single-family homes per year. That total is spread across places by home value alone. No place goes below 0.2345 a year, a minimum taken from Madison's own 2022–2025 permits (0.1876 divided by 0.8).
6. Multiplying 1,839,569 homes by the rate in each year (1.064, 1.367, 1.422, 1.771 and 1.771 per 1,000) gives 1,957, 2,515, 2,616, 3,257 and 3,257 permits, or 13,601 ADU permits over Years 1–5.
7. For the range, the model hides each of the 6 non-California states in turn and predicts it from the others. The root mean square log miss is 0.223. Multiplying that by 2.015 (the t value for 5 degrees of freedom) gives a factor of 1.568 either side of the central: 8,674 to 21,328. 5 of the 6 hidden states fall inside their own range; Oregon falls outside.
8. Two comparison scenarios use the same steps with a different level: like the slowest states (Oregon and Rhode Island), 11,152; like California, 20,441.

| Part | ADUs |
| --- | --- |
| Places studied | 7 states with statewide ADU laws: California, Washington, Oregon, Massachusetts, Maine, Rhode Island and Utah. California's data cover 457 cities and counties, which show how places differ within a state. |
| Data collection | ADU permit counts come from the reports each of the 7 states publishes. Census permits have no ADU category, so ADUs cannot come from them. All sources are fetched by script today. 2 are rehosted with a checksum lock as fallbacks: the BuildinganADU California sheet and the Massachusetts ADU Tracker. Massachusetts's site refuses scripts, so its locked copy is used on every build. 2 are not rehosted because their terms do not allow redistribution: the Maine and Utah reports. They are fetched live, and only their checksums are stored. |
| Modeling and testing | One pooled model of the 7 states predicts each place's ADU rate once a law is in force. Places with higher home values have higher rates. At the same home value, places with higher household incomes have lower rates. Each of the 6 states outside California was hidden in turn and predicted from the others. The range is a 90% hold-out range, sized from those misses to aim at catching the real result 9 out of 10 times. 5 of 6 hidden states fell inside; Oregon fell outside. California is not one of the hidden states, because its law is stronger than the modeled law (it allows several ADUs per lot and a funded state agency enforces it), so missing it would not test the modeled law. A later check hid California anyway: the model predicted 1.05 ADU permits per 1,000 single-family homes a year against an actual 2.88, well outside the range (post hoc; section 5). A fake-law test is not possible, because states without a law publish no state-level ADU counts. |
| How we apply it to Wisconsin | Each place's rate is applied to its single-family homes, 1,839,569 in all, with a build-up that reaches full size in Year 4. Statewide, the law produces 8,674 to 21,328 ADU permits over Years 1–5 (typical 13,601). This counts all ADUs the law produces, not only those beyond today's. |

**Details.**

**Places studied.** The 7 states with a statewide ADU law and a permit data source whose licence allows use: California, Washington, Oregon, Massachusetts, Maine, Rhode Island and Utah. Coverage of each state's single-family homes: Rhode Island 81–87%, Massachusetts 81%, Utah 80%, Maine 73%, Washington 52% (outside Seattle) and Oregon 31% (32 cities). California covers 457 jurisdictions. Vermont is out: it had only a one-county inventory and no licence.

**Equation.** For each Wisconsin place a and year t:

```latex
\text{ADU}_{a,t} = \frac{H_a}{1000} \times y_a \times \text{ramp}_t
```

| Symbol | Meaning |
| --- | --- |
| H(a) | Single-family (one-unit detached) homes in place a |
| y(a) | The with-law rate at full size: ADU permits per 1,000 single-family homes per year |
| ramp(t) | 0.601, 0.772, 0.803, 1.0 and 1.0 in Years 1–5 |

**The with-law rate.** A pooled model is fitted on the law states' rates by place and year since the law. On the log scale it has one common level for all states once a statewide law is in force, plus terms for the place's home value relative to its state, its household income and its number of homes. California's jurisdictions teach the model how places differ within a state. The fit is applied to Wisconsin's places. Each place's value gap is capped at the largest seen in California.

**Worked example: Madison.** H = 53,292 single-family homes and y = 2.351. ADU permits over Years 1–5 = 53.292 × 2.351 × (0.601 + 0.772 + 0.803 + 1 + 1) ≈ 523. By year: 75.3, 96.7, 100.6, 125.3 and 125.3.

**Range.** Each of the 6 states outside California is hidden in turn. The model is refitted without it and predicts it. The root mean square (RMS) of the log misses is 0.223. With t = 2.015 (5 degrees of freedom):

```latex
\text{range} = \text{typical} \times e^{\pm 2.015 \times 0.223} = 13{,}601 \times [0.638,\ 1.568]
```

That gives 8,674 to 21,328 ADU permits.

**Tests.**

| Hidden state | Observed rate | Predicted rate | Log miss | Inside its range? |
| --- | --: | --: | --: | --- |
| Washington | 0.77 | 1.00 | +0.265 | Yes |
| Oregon | 0.90 | 1.37 | +0.419 | No |
| Rhode Island | 1.13 | 1.09 | −0.028 | Yes |
| Massachusetts | 0.92 | 1.17 | +0.235 | Yes |
| Maine | 1.24 | 1.17 | −0.057 | Yes |
| Utah | 1.29 | 1.39 | +0.081 | Yes |

Rates are ADU permits per 1,000 single-family homes per year. 5 of 6 hidden states fall inside the range built from the other 5. This is a small sample: with 6 states, a correctly sized 90% range catches all 6 only about 53% of the time.

**Fake-law test: not possible.** No state without a statewide ADU law publishes a statewide ADU count. Census permits have no ADU category, so fake law states have no ADU data to test on.

**Richer models.** A test with 98 variables failed to predict hidden states better than the simple model. The 20 single Census variables tested on 2 December 2026 also failed.

### 4.4 Middle housing

**Scenario definition.** The middle housing scenario models a Wisconsin state law that allows 2 to 6 homes, including townhouses, on every lot now zoned for one house. It covers all 1,839,569 single-family homes in Wisconsin (Census American Community Survey 2020–2024, detached and attached), with no places left out. The outcome is extra homes permitted in buildings with 2 to 4 units, as the Census counts them, on top of the all-housing baseline, summed over Years 1–5. Homes in 5–6 unit buildings, and townhouses that the Census files as single homes, are shown separately, not added to the main number.

**Logic flow.**

*Diagram: Middle housing: +1,570 homes, a range that crosses zero (middle housing logic flow · 6 steps)*

The numbered steps below give each box in full.

1. From each state's statute text, we list every state with a statewide law allowing 2 or more homes on single-house lots, and the date it took effect. We keep the four with at least two full years of permit data by 2025: Oregon, California, Maine and Vermont.
2. From the Census Building Permits Survey place files, we take homes permitted each year in 2–4 unit buildings for every permit-issuing place, for years before and after each law (for example, Oregon 2015–2019 against 2023–2025).
3. We divide each place's permits by its single-family homes from the American Community Survey, which gives homes permitted per 1,000 single-family homes per year. We compare each place in a law state with places of half to twice its population in the same Census region, in states with no such law.
4. Across the four states, the law places' rate rose by 0.225 extra homes in 2–4 unit buildings per 1,000 single-family homes per year relative to their comparison places (about +33%).
5. We repeat the same steps on 10,000 fake sets of four states, drawn from 34 states with no such law. Their spread gives a 90% range of −0.069 to +0.648 extra homes per 1,000 single-family homes per year.
6. We multiply each rate by Wisconsin's 1,839,569 single-family homes. That gives about +415 extra homes in 2–4 unit buildings per year at full size (range −127 to +1,193 per year).
7. For timing, Year 1 gets the measured first-year share of about −21% of full size (the average of Oregon 2022, California 2022 and Vermont 2023), and Years 2–5 get full size. So the five-year total is +1,570 extra homes in 2–4 unit buildings (90% range −482 to +4,515).
8. Beside that number, the tool shows three more views: the same effect with no slow start (−637 to +5,962 extra homes); all 1–4 unit buildings (central +3,867 extra homes, too noisy for a range); and a hold-out check, in which each state's 90% range, built from the other three, contained its actual result in 4 of 4 states.

| Part | Middle housing |
| --- | --- |
| Places studied | 4 law states (Oregon, California, Maine and Vermont), measured in 450 of their places: 307 cities and villages and 143 towns. They are compared with 2,074 similar places in 8 states with no such law. 34 states with no such law supply the fake law states. |
| Data collection | 3 main sources: Census Building Permits Survey place files, ACS single-family homes, and Census county adjacency. 4 more sources feed only the How sure page. All are fetched by script today. 0 are rehosted as fallbacks. 0 are kept from rehosting by their terms. |
| Modeling and testing | For each law state, homes in 2–4 unit buildings before and after the law are compared with similar places over the same years. In all 4 states, they rose more than in comparison places, by 33% on average. The same method was run on 10,000 sets of 4 fake law states. The 90% effect interval from those fake law states (−21% to +92%) includes zero, so the test reads "we do not know". In a hold-out check, each state was predicted from the other three, with a range sized for one state: 4 of 4 landed inside. The typical miss was 1,849 Wisconsin homes over Years 1–5. |
| How we apply it to Wisconsin | The measured rate is applied to all 1,839,569 single-family homes, with a slow first year. Statewide, the law adds −482 to +4,515 extra homes in 2–4 unit buildings over Years 1–5 (central +1,570). That is −0.4% to +3.8% of the baseline. |

**Details.**

**Places studied.** Four states with a statewide middle housing law that bound in time to measure: Oregon (66 places), California (224), Maine (85) and Vermont (75). The 2,074 comparison places come from 8 states with no such law. The fake law states are drawn from 34 screened states.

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

All figures are homes in 2–4 unit buildings per 1,000 single-family homes per year. Across the four states the result is +33% (90% range −21% to +92%), or +0.23 (−0.07 to +0.65) per 1,000 single-family homes per year.

**Equation for Wisconsin.**

```latex
\text{extra} = \frac{H}{1000} \times r \times \sum_{t=1}^{5} \text{timing}_t, \qquad \text{timing} = (-0.214,\ 1,\ 1,\ 1,\ 1)
```

With H = 1,839,569 and r from −0.07 to +0.65, this gives −482 to +4,515 extra homes over Years 1–5. The central (r = +0.23) gives about +1,570. Each place gets a share in proportion to its single-family homes.

**Tests.**

| Test | Result |
| --- | --- |
| Fake-law test | The same statistic was run on 10,000 sets of 4 fake law states. The real result sat at the 85th percentile. A clear reading needed the 95th, fixed before the count, so the test reads "we do not know". |
| Hold-out prediction (post hoc, 14 December 2026) | Each state was predicted from the mean of the other three. RMS miss = 0.27 per 1,000 single-family homes per year, or about 1,849 homes over Years 1–5 in Wisconsin terms. Each state's range is the prediction plus the 5th–95th percentile spread of single fake law states run with that state's years. 4 of 4 states landed inside. These ranges are 6,700 to 13,600 homes wide, because each is sized for one state, not for the four-state average. |
| Leave one state out | Mean differences of +0.11 to +0.28, all positive. |

The measure (2–4 unit homes) and the four states were chosen after raw state trends in this measure had been seen. Every headline from this test carries that disclosure.

### 4.5 Transit-oriented density

**Scenario definition.** The modelled law requires by-right apartment districts on over 15% of the lot acres within ¼ mile of qualifying rail, streetcar and commuter rail stations. The districts allow buildings up to 85 ft (7 stories), with no parking minimums. In Wisconsin today that covers about 770 lot acres around 17 stations: Milwaukee's streetcar (The Hop), the Kenosha streetcar and Kenosha's Metra station. The outcome is extra new homes of every building size on that land, beyond what current law would bring, over Years 1–5 after the law takes effect.

**Logic flow.**

*Diagram: Rezoned rail stations in 11 places, applied to Wisconsin: 1,318 homes (TOD logic flow · 6 steps)*

The numbered steps below give each box in full.

1. We took 115 rezonings near rail stations in 10 US cities (11 places, about 2003–2020). From city parcel and permit records, we counted new homes on every lot within ¼ mile of 609 rezoned stations and 673 similar stations that were not rezoned.
2. For each place, we compared how much faster new homes were built near the rezoned stations than near the comparison stations, in the five years after the rezoning against the years before. That gives each place's effect in extra homes per 100 lot acres a year.
3. We averaged the 11 places equally, which gives 34.2 extra homes per 100 lot acres a year.
4. From the National Transit Map, we selected every active rail, streetcar and commuter rail stop inside Wisconsin. We merged stops within 150 m into 17 stations and summed the lot acres within ¼ mile of them from city and statewide parcel files: 770 lot acres.
5. Multiplying the average effect by that land over five years (34.2 × 770 ÷ 100 × 5) gives the central estimate of 1,318 extra homes over Years 1–5. That is about 891 in Milwaukee and 427 in Kenosha, and 1.1% of the 118,148 homes expected statewide under current law.
6. To set the projected range, we repeated steps 1–3 with 10,000 sets of fake reform stations (stations that were never rezoned, treated as if they had been) and applied the spread of those fake results to Wisconsin's land. That gives 493–2,157 extra homes, a 90% range. Only 35 of the 10,000 fake sets were as large as the real result.
7. We spread the five-year total across Years 1–5 with a smooth S-shaped build-up, because it best predicted each place's yearly pattern when that place was left out. It gives 3%, 12%, 37%, 36% and 12% of the total by year. This shape was chosen after the measured build-up was seen, and its win depends on 3 of the 10 cities.

| Part | Transit-oriented density |
| --- | --- |
| Places studied | 11 places in 10 cities with rail transit: Philadelphia, Chicago, Seattle (2 places), Denver, New York, Salt Lake City, Saint Paul, Charlotte, Portland and Austin. Together they hold 115 rezonings, 609 reform rail stations and 673 comparison rail stations. |
| Data collection | 85 public datasets, all fetched by script today. 7 of the 11 places' data sets are rehosted with a checksum lock as fallbacks. 4 are not rehosted because their terms do not allow redistribution: New York, Philadelphia, Chicago (Cook County) and Saint Paul. They are fetched live. Wisconsin stations come from the National Transit Map and agency schedules. |
| Modeling and testing | In each place, homes permitted per 100 lot acres near reform stations are compared with comparison stations, before and after. The same method was run on 10,000 sets of fake reform stations. The range is a 90% effect interval: the measured effect, widened by the spread of the middle 9 out of 10 fake results. Only 35 of the 10,000 fake sets were as big as the real result. In a hold-out check, 7 of 10 cities fell inside the range built from the others (70%, against the 9 out of 10 goal). |
| How we apply it to Wisconsin | The average gain is applied to the lot land within ¼ mile of rail, streetcar and Metra stations: 17 stations, about 770 lot acres. Statewide, the law adds 493 to 2,157 extra homes over Years 1–5 (central 1,318): 891 in Milwaukee, 427 in Kenosha and 0 in Madison. That is 1.1% of the 118,148-home baseline. |

**Details.**

**Places studied.** 11 US places that zoned districts near rail stops covering under 30% of the lots within ¼ mile: Philadelphia, Chicago (2015), Seattle (Mount Baker and Othello), Denver, New York, Salt Lake City, Saint Paul, Charlotte, Portland (2020) and Austin.

**The comparison.** In each place, homes permitted near reform stops are compared with homes near similar stops that got no reform, before and after. Comparison stops are in the same city, so they share its market and years. The result is extra homes per 100 lot acres per year within ¼ mile.

**Equation for Wisconsin.**

```latex
\text{extra} = e \times \frac{A}{100} \times 5
```

| Symbol | Meaning | Value |
| --- | --- | --- |
| e | Average gain in the 11 places: extra homes per 100 lot acres per year within ¼ mile | 34.21 |
| A | Wisconsin lot acres within ¼ mile of qualifying stations | 770 |
| 5 | Years | 5 |

So extra = 34.21 × 770 ÷ 100 × 5 ≈ 1,318 homes over Years 1–5. Each place gets a share in proportion to its lot acres near stations. The build-up follows an S-curve: 2.5%, 12.4%, 36.7%, 36.3% and 12.1% in Years 1–5.

**Range (fake-law test).** In each of the 11 places, stops that got no reform were picked at random and treated as if rezoned, 10,000 times. The range is the real result minus the 95th and the 5th percentiles of the fake results:

```latex
\text{range} = [\,e - 21.40,\ e + 21.79\,] \times \frac{A}{100} \times 5
```

That gives 493 to 2,157 homes. 35 of 10,000 fake sets were as big as the real result. The range is not widened, because it is built from fake-law estimates, as for middle housing.

**Tests.**

| Test | Result |
| --- | --- |
| Fake-law test | 35 of 10,000 fake sets were as big as the real result. |
| Hold-out prediction | 7 of 10 cities fell inside the range built from the others. Earlier: on hidden places, no model beat the plain average of the other places (median error: average 19.3, zero 28.1, best model 22.3 extra homes per 100 lot acres per year). |
| Leave one place out | 972 to 1,576 homes, leaving each place out in turn. |
| Richer models | A test with 91 Census variables, and 8 methods on 12 local traits, never beat the plain average. |

### 4.6 Adding up to places and districts

Every result is computed for each of Wisconsin's 1,925 city, village and town pieces. A municipality is split where it crosses a county line. Pieces add up exactly to the 72 counties and the state. Districts get shares of each municipality's result, by where its single-family homes sat in 2020 census blocks (ADUs and middle housing) or by where its land near stations sits (TOD). Any part that cannot be placed is shown as a "not allocated" row, never dropped.

## 5. Limitations and known edge cases

This section sets out what the model cannot tell policymakers, and the edge cases where its results are weakest.

The main limit is transfer: every reform effect is measured outside Wisconsin. The tests in section 4 check the transfer on places the method has not seen, but no test can check Wisconsin itself before a law passes.

### 5.1 Limits shared by every scenario

- **Permits are not completions.** Some permitted homes are never built. The count leaves out homes added without a permit.
- **No rents, prices or displacement.** The tool says nothing about who lives in the new homes or what they cost.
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
- **Oregon fell outside its hold-out range.** Five of the six hold-out misses are over-predictions.
- **Partial coverage.** Oregon's data cover 31% of its single-family homes and Washington's 52%. Counts are scaled up by reporting share, which assumes non-reporting towns permit at the same rate.
- **Overlap with the baseline.** Census permit counts may already include some of today's ADUs. We assume 42%, from a California regression (2018–2025); other methods give between none and about half, and the share differs by permit office. How Wisconsin permit offices report ADUs is unknown. Removing that overlap gives 13,318 ADU permits over Years 1–5 (13,264 to 13,601 across the 0% to 50% range).
- **What it cannot say.** It cannot say which local policies raise uptake. It cannot say how many permitted ADUs are finished or rented.
- **Edge case: very high-value villages.** 8 small areas (2,852 homes) sit further above Wisconsin's typical home value than any California place does above California's. Their value gap is capped. This moves homes between places, not the state total.

### 5.4 Middle housing

- **The evidence cannot yet tell.** The range crosses zero. Most of the range is above zero, but it includes a small fall.
- **The modelled law is broader than any tested.** The four laws allowed at most 4 homes per lot, often 2 or 3. The modelled law allows 6. No study measures what that difference adds.
- **5- and 6-unit buildings are not counted.** Census puts them in the 5+ group.
- **Townhouses.** Census files some townhouses and split-lot homes as one-unit homes. Records that include them are 1.5 to 3.2 times the Census 2–4 counts.
- **California is a package.** California's result includes its other 2022–2025 housing laws.
- **Open backdoors.** A housing shortage or other shock that starts the same year as a law, local reforms in comparison places on no list, and state housing funding programs could each move the result.

### 5.5 Transit-oriented density

- **Chosen land versus a mandate.** The 11 places chose their district land, often land builders already wanted. A state mandate makes every city act, on land it may pick less well, so it may do less.
- **Rail stations only.** Every studied place was a rail station. No studied place had bus rapid transit. The bus sensitivity applies the rail rate to bus stations, untested.
- **Districts, not citywide upzoning.** The effect describes districts covering under 30% of the land near stops. It does not describe broad citywide upzoning.
- **Rezoning plus parking relief.** 7 of the 11 districts had no parking minimums, 2 cut them partly and 2 kept them. The cases cannot separate the two.
- **Shift from nearby.** Next to the rezoned land, building did not drop in any of the 11 places. Counting every lot within 1 mile of the stations, the gain stays positive: 9.6 extra homes per 1,000 city homes over 5 years (90% range 1.5 to 22.1). In 6 of the 11 places, part of the ¼-mile gain is offset farther out. We cannot rule out moves from farther away in the region. Three planned tests were too coarse to tell: whole-city permits could only detect effects 4 to 6 times the gain, Chicago's suburbs a dip 18 times the largest plausible one, and in Salt Lake City up to 83% of the gain could be building that moved. These tests ran on 5 December 2026, before the 14 December data corrections, and were not rerun (docs/tod/SHIFT\_TEST\_PLAN.md, section 8).
- **Local engagement.** A statewide law can pre-empt local zoning and go farther than the studied reforms. It will not match the effect of each city drawing its own map.
- **Concentration. **With rail stations only, the extra homes land in Milwaukee (891) and Kenosha (427). Madison gets none, because it has no rail stations.
- **Data gaps.** Green Bay has no current schedule. Milwaukee's schedule is from 2025.

### 5.6 Choices made after seeing results (post hoc)

These choices were made after some results were seen. Each is labelled here so readers can judge them.

| Date | Scenario | Choice | Effect |
| --- | --- | --- | --- |
| 2026-12-14 | ADUs | Main fit uses the 7 law states only; 5 cities and Wisconsin permit data moved to sensitivities, except Madison's permits, which still set the minimum rate of 0.2345 ADU permits per 1,000 single-family homes a year | 13,076 (8,261–20,698); was 10,758 (7,885–14,679) |
| 2026-12-15 | ADUs | The 4.9% cut for ADUs built on vacant lots is moved from the main result to a sensitivity | 13,601 (8,674–21,328); was 13,076 (8,261–20,698) |
| 2026-12-14 | TOD | Main stations are rail, streetcar and Metra only; bus rapid transit becomes a sensitivity | About 1,318 (493–2,157) |
| 2026-12-14 | Middle housing | Hold-out prediction check added | No change to the range |
| 2026-12-10 | ADUs | Vermont out of the fit and the test states: it has no statewide permit data source | Range was 8,055–13,666 |
| 2026-12-02 | ADUs | California hold-out check run | Missed low (section 5.3) |
| 2026-11-10 | Middle housing | Year 1 timing set to the measured slow start (−21%) | Lines −482 / +1,570 / +4,515; flat timing −637 / +2,073 / +5,962 |
| 2026-11-06 | Middle housing | Measure (2–4 unit homes) and four states chosen after raw trends were seen | Disclosed in every headline |

## 6. Sensitivity notes

This section shows how sensitive our results are to key inputs and assumptions, that is, what changes when one input changes.

Each sensitivity changes one input or assumption and keeps the rest. Each is labelled by what it moves: the statewide result, only where the homes land, or only the current-law baseline. All figures are homes over Years 1–5 in Wisconsin.

### 6.1 Baseline

| Change | Result | Main result |
| --- | --: | --: |
| Pull the 3-year average toward the long-run rate | 126,207 homes | 118,148 |
| Raise places where ACS shows clearly more new homes than permits (tested, dropped) | +548 homes (+0.5%) | 118,148 |
| Fix Milwaukee with the city property file (tested, dropped; development only) | +5,852 homes | Census only |
| For comparison: homes Census counted in 2021–2025 | 117,405 homes | Not a forecast |

Both tested adjustments were dropped. The ACS raise changed little and had no published precedent. The Milwaukee fix used city data that no other state can repeat the same way.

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

**What moves the result most.** Uptake differs by state. The gap between "like Oregon and Rhode Island" and "like California" is 9,491 ADU permits. That is more than three times the largest data-side change (no ramp, +2,602).

**Outside check.** Pew (October 2026) found that big US cities with permissive ADU rules permitted 81 ADUs per 100,000 residents in 2025. Outside California the figure was 26. Our range is about 29 to 72 ADU permits per 100,000 Wisconsin residents a year. Pew studies big cities in one year, while our figure covers all of Wisconsin over a three-year build-up, so the comparison is indicative only.

### 6.3 Middle housing

| Change | Lower | Central | Upper |
| --- | --: | --: | --: |
| Main result: extra homes in 2–4 unit buildings | −482 | +1,570 | +4,515 |
| Flat timing (no Year 1 dip) | −637 | +2,073 | +5,962 |
| Stronger reform (×1.2, a possibility, not a measured result) | −581 | +1,891 | +5,440 |
| Add an estimate for 5–6 unit buildings (extra only) | −99 | +322 | +925 |
| Side line: extra homes in 1–4 unit buildings | −9,654 | +3,867 | +15,799 |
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

### 6.4 Transit-oriented density

| Change | Extra homes, Years 1–5 | Moves |
| --- | --: | --- |
| Main: rail, streetcar and Metra stations (pending) | 1,318 (493–2,157) |  |
| Add bus rapid transit stations (CONNECT 1, Rapid Route A) at the rail rate | 9,739 (3,646–15,941) | Statewide result |
| Scale the 11-place effect up to the law's full 15% of land | 1,638 | Statewide result |
| Rezoned lots' own gain only (edge test) | 510 | Statewide result |
| Leave one study place out (range of results) | 972 to 1,576 | Statewide result |
| Where the main result lands | Milwaukee 891; Kenosha 427; Madison 0 | Where homes land only |

**What moves the result most.** The land the district covers. A district on more land adds more homes, but among the 11 places the gain per acre fell as districts grew, so bigger districts are less certain.

## 7. Intended users and appropriate use cases

We built the tool so that a policymaker without a technical background can understand what it does, what it assumes, and what it cannot tell them. We favour statewide breadth over parcel-level precision, and we designed the method so it can be repeated in other states.

The tool is built for Wisconsin state legislators and their staff. It also serves local officials, agency analysts and researchers who want to know how big a state law's effect could be, and how sure anyone can be.

### 7.1 Users

| User | What they need | Where the tool answers it |
| --- | --- | --- |
| State legislators | How many homes a law could add, and how sure we are | Summary tab: the projected range for each reform |
| Legislative staff and agency analysts | What drives the number and what changes it | Why and How sure tabs; this document |
| Local officials | Where the homes would go | Where tab: counties, cities, villages, towns, and Assembly and Senate districts |
| Researchers and other states | How to check or rebuild the numbers | The public repository; two commands rebuild the tool |

No login is needed. The browser runs no model: it reads a precomputed bundle, so it is fast on any device.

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
- Ranking the reforms by their numbers. Each counts different homes, so we say how sure we are about each one instead.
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

*Accessory dwelling units*

- Horowitz, A., Staveski, A., and Rodnyansky, S. (2026). "Accessory Dwelling Units Can Meaningfully Boost Housing Supply." The Pew Charitable Trusts, 21 October. https://www.pew.org/en/research-and-analysis/reports/2026/10/accessory-dwelling-units-can-meaningfully-boost-housing-supply
- Hamilton, E., and Peterson, E. (2025). "A Taxonomy of State Accessory Dwelling Unit Laws, 2025." Mercatus Center, August. https://www.mercatus.org/research/policy-briefs/taxonomy-state-accessory-dwelling-unit-laws-2025
- Marantz, N., Elmendorf, C., and Kim, Y. (2023). "Evaluating California's Accessory Dwelling Unit Reforms." *Cityscape* 25(2).
- Chapple, K., et al. (2020). "ADU Scorecard: Interim Report." UC Berkeley Center for Community Innovation.
- Gray, M. N. (2024). "California ADU Reform: A Retrospective." California YIMBY. https://cayimby.org/wp-content/uploads/2024/01/CAY-ADU\_Report-2024-v4.pdf
- Boston Indicators (2026). "ADUs Turn One." https://www.bostonindicators.org/-/media/indicators/boston-indicators-reports/report-files/2026/adus-turn-one.pdf
- Wisconsin Policy Forum (2023). "Building Blocks." https://wispolicyforum.org/wp-content/uploads/2023/07/BuildingBlocks\_FullReport.pdf

*Middle housing and upzoning*

- Greenaway-McGrevy, R., and Phillips, P. C. B. (2023). "The impact of upzoning on housing construction in Auckland." *Journal of Urban Economics* 136, 103555. https://doi.org/10.1016/j.jue.2023.103555
- Greenaway-McGrevy, R. (2025). "Can zoning reform increase housing construction? Evidence from Auckland." Economic Policy Centre Working Paper 017, University of Auckland.
- Maltman, M., and Greenaway-McGrevy, R. (2025). "Going it alone: The impact of upzoning on housing construction in Lower Hutt." *Journal of Housing Economics* 67, 102032. https://doi.org/10.1016/j.jhe.2024.102032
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

*Laws.* State ADU laws are listed with their sources in `docs/adu/LAW_DATE_SOURCES.md`. Middle housing laws: Oregon HB 2001 (2019), California SB 9 (2021), Maine LD 2003 (2022) and Vermont Act 47 (2023). TOD study-place ordinances are listed in `docs/tod/`.

**Data publishers** are listed in section 3.1, with full URLs in `docs/DATA_PROVENANCE.md`.
