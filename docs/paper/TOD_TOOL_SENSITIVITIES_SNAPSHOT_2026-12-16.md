# TOD tool sensitivities: snapshot, 16 December 2026

Every TOD How sure what-if as it stood before the plain-words polish, so it can be restored. Run `tod-79efb47fa0`, from `main` at `0ca8828`. Values are extra homes permitted near major transit stops in Wisconsin, Years 1–5. The main estimate is 1,318.

## Chart rows (`howsure.json` `tornado.rows`)

| Id | Label on the page before | Kind | Value |
| --- | --- | --- | ---: |
| `main:little` | Lower line | current | 510 |
| `main:strong` | Upper line | current | 1,638 |
| `typical_range:typical_low` | Central, one place left out: lowest | current | 972 |
| `typical_range:typical_high` | Central, one place left out: highest | current | 1,576 |
| `little_range:little_low` | Lower line, low end of its 90% range | current | 294 |
| `little_range:little_high` | Lower line, high end of its 90% range | current | 746 |
| `strong_range:strong_low` | Upper line, one place left out: lowest | current | 1,160 |
| `strong_range:strong_high` | Upper line, one place left out: highest | current | 2,188 |
| `district_10:strong` | District of 10% of land instead of 15% | current | 1,092 |
| `district_25:strong` | District of 25% of land instead of 15% | current | 2,729 |
| `line_age_matched:typical` | Check: compared with stops on lines of similar age (some opening years coded from agency pages) | current | 893 |
| `upper_2x2:strong` | Check: upzoning with new transit lines (some opening years coded from agency pages) | current | 1,732 |
| `upper_2x2_trend_adjusted:strong` | Check: the same, minus growth under way before the reforms (some opening years coded from agency pages) | current | 724 |
| `brt_served_at_rail_rate:typical` | Bus rapid transit added at the rail rate (post hoc) | current | 9,739 |
| `optiond_lower:little` | Former lower: best lot model | earlier | 106 |
| `former_strong_auckland:strong` | Former strong: Auckland | earlier | 707 |
| `la_toc_little:little` | Earlier little: Los Angeles transit program | earlier | 7 |
| `stacy_typical:typical` | Earlier typical: average loosening reform | earlier | 103 |

## Table: What-ifs that change the law's addition (`law_addition`)

| Id | Label on the page before | What it means, before | Main estimate |
| --- | --- | --- | ---: |
| `ramp_new_york` | Timing: New York rezonings' build-up (the former ramp) | Each line spread over the years like the build-up measured after the New York rezonings, the timing used before 11 November 2026: most homes in Year 4, few in Year 5. Changes timing only; the five-year totals stay the same. | 1,318 |
| `ramp_year5_alt` | Smoother final year (New York build-up) | The former New York build-up with Year 5 set to the average of Years 3–5 instead of its measured drop. Changes timing only; the five-year totals stay the same. | 1,318 |
| `typical_range` | Central line at the low and high ends of its range | The 11 places' average recomputed 11 times, each time leaving one place out. |  |
| `strong_range` | Upper line at the low and high ends of its range | The 11 places' scaled average recomputed 11 times, each time leaving one place out. |  |
| `little_range` | Lower line at the low and high ends of its range | The 90% range of the edge test, from resampling stretches of boundary. Leaving out one place at a time gives about 200 to 630. |  |
| `district_10` | District of 10% instead of 15% | The upper line's method (the places' pooled effect per share of land zoned) at a 10% district. |  |
| `district_25` | District of 25% instead of 15% | The same at a 25% district. The places' effect fell as their district share grew, so this may overstate. |  |
| `optiond_lower` | Former lower: the best lot model | The lower line before 3 November 2026: a model of each lot's new homes with lot and place traits. No model beat the plain average on places it had not seen. |  |
| `upper_2x2` | Upzoning with new transit lines | Near lines that were new when the reform came, rezoned stops against new-line stops not rezoned (7 and 9 places). The upper line for part of 3 November 2026, until its before-reform check failed. Those cities chose to rezone around their new stations. Check, not a scenario: some stations' opening years (Charlotte's 2018 Blue Line extension, Denver's 2016 A Line, Austin's 2010 MetroRail) are coded into the script from agency line histories, not read from a data file (LINE_CODES in scripts/run_tod_causal_line_age.py). |  |
| `upper_2x2_trend_adjusted` | Upzoning with new transit lines, minus the growth already under way before the reforms (fake-years check) | The before-reform check failed. Rezoned stops on new lines were already gaining 30.2 extra new homes per 100 lot acres a year before any reform (90% range 12.0 to 50.7). Taking that out leaves 18.8 a year: about 724 homes over Years 1–5 (90% range −357 to 1,760; leaving out one place at a time, 301 to 1,247). |  |
| `line_age_matched` | Check: compared with stops of a similar age (some opening years coded from agency pages) | Each reform stop compared only with stops on lines of a similar age, so new-line growth is not counted as the reform's. Denver and Charlotte fall most. Check, not a scenario: some stations' opening years (Charlotte's 2018 Blue Line extension, Denver's 2016 A Line, Austin's 2010 MetroRail) are coded into the script from agency line histories, not read from a data file (LINE_CODES in scripts/run_tod_causal_line_age.py). | 893 |
| `brt_served_at_rail_rate` | Bus rapid transit added at the rail rate (post hoc) | Madison's Rapid Route A and Milwaukee's CONNECT 1 added, at the stops their own buses serve: effect measured at rail stations, applied to bus rapid transit. Post hoc: this rule was chosen after the numbers were seen. Left out of the lines because bus stops are held to a very high standard and no studied place had bus rapid transit. Madison counts: Data provided under license granted by City of Madison, WI, Metro Transit. | 9,739 |
| `former_strong_auckland` | Former strong line: Auckland | Auckland, New Zealand, upzoned three-quarters of its residential land in 2016 and permitted 21,808 extra homes over 2016–2021 (4.1% of its homes, per upzoned home). Timed like Auckland. |  |
| `la_toc_little` | Earlier little line: Los Angeles's transit program | Los Angeles's Transit Oriented Communities program (2017) added 0.04 percentage points to the city's housing growth over six years (per upzoned home). It required affordable homes, which the modelled law does not. |  |
| `stacy_typical` | Earlier typical line: the average loosening reform | Stacy and others (2023): about +0.8% more addresses after a loosening reform in 1,136 US cities. Most of those reforms were about accessory dwellings and lot sizes, not transit. | 103 |

## Table: What-ifs that change where the homes land (and, for the stop rules, how many homes are near stops) (`where_homes_land`)

| Id | Label on the page before | What it means, before | Main estimate |
| --- | --- | --- | ---: |
| `no_suburbs` | Only Milwaukee and Madison get homes | Places outside the two cities (Kenosha) get none of the extra homes. Madison has no qualifying station, so Milwaukee gets them all. Statewide totals are the same. | 1,318 |
| `rapid_only` | Rail and rapid transit stations within ½ mile count as near stops | Changes which homes count as near stops (bus rapid transit too, and ½ mile), so current law near stops changes. The law's extra homes stay the same: the district is within ¼ mile of rail, streetcar and commuter rail stations either way. | 1,318 |
| `high` | Buses every 20 minutes count as near stops too | Adds 20-minute bus routes within ¼ mile, including Eau Claire's, to the area counted as near stops. The law's extra homes stay the same. | 1,318 |
| `b_half` | All 15-minute stops count within ½ mile | Bus stops get the same ½ mile as stations in the area counted as near stops. The law's extra homes stay the same. | 1,318 |

## Table: What-ifs that change current law only (`baseline_only`)

| Id | Label on the page before | What it means, before | Main estimate |
| --- | --- | --- | ---: |
| `baseline_low` | Low current-law path | The low end of a range that aims at 90%, built from all states' past five-year outcomes and set around Wisconsin's central (0.46 times the central). | 1,318 |
| `baseline_high` | High current-law path | The high end of a range that aims at 90%, built from all states' past five-year outcomes and set around Wisconsin's central (1.77 times the central). | 1,318 |
