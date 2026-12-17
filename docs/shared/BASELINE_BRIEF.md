# Baseline: background for the slides

Written 2026-12-11 by the baseline thread. Background detail for the presentation, a little more than the slides will show.

**Which version.** Baseline version 6, Census only (Ryan, 2026-12-11). See [HOUSING_BASELINE.md](HOUSING_BASELINE.md).

## The question the baseline answers

How many homes would Wisconsin permit in 2027–2031 under current law? Every reform scenario is measured against this number.

- **Unit:** homes in permits issued (Census "housing units authorized"), all building sizes.
- **Period:** five calendar years, 2027–2031.

## 1. Places studied

| Purpose | Places | Years |
| --- | --- | --- |
| Testing the forecast method and its range | 50 states + DC (51) | Forecasts made 1992–2020, each checked against the next 5 years |
| The Wisconsin forecast | Wisconsin statewide | Built from 2023–2025 permits |
| Views inside Wisconsin | 1,925 cities, villages and towns; 72 counties | Same |

- **Why all states:** Wisconsin alone has too few five-year periods to test a range. Pooling the other 50 states gives about 30 times as many checks.
- **Leave-one-state-out:** each state is tested only against a range built from the other 50, so no state grades its own homework.

## 2. Data collection

| Data | Source | What it gives | How it's fetched |
| --- | --- | --- | --- |
| Building Permits Survey, state files | U.S. Census Bureau | Homes permitted by state, year and building size, 1990–2025 | Script download from census.gov |
| Building Permits Survey, place and county files | U.S. Census Bureau | Homes permitted by city, village, town and county | Script download |
| American Community Survey 5-year | U.S. Census Bureau | Homes per place (rates and the place split) | Script download |
| TIGER boundaries, metro areas, population estimates | U.S. Census Bureau | Place and county geography | Script download |

- **Every input is public, from Census, and downloaded by script.** No hand-collected data and no manual steps.
- **No city data.** Milwaukee's property and permit files were used only during development to check Census. They are cited on the limits page, not used by the tool (contest organizers' guidance, 2026-12-10).
- **Census as published.** No hand edits to Census numbers.

## 3. Modeling methods and testing

### The forecast rule

**Five-year forecast = average yearly permits over the last 3 years × 5.**

The rule was picked by a pre-registered test of 9 candidates (the "bake-off"). The plan was locked before results, and an independent audit checked the plan and the results.

- **Test:** 51 states × 21 start years (2000–2020). Each forecast used only data available at the time.
- **Score:** typical miss of the five-year total, log scale.

| Candidate | Score (lower is better) |
| --- | ---: |
| Flat 3-year average (chosen) | 0.336 |
| Flat 5, 7 or 10-year average | 0.366–0.390 |
| Long-run rate per existing home | 0.401 |
| 3-year average pulled toward the long-run rate | 0.324 |
| Trend lines | 0.398 and worse |
| Regional pooling | 0.332 |

- Trend lines did worst: past trends did not continue.
- The flat rule ranked third of 9. The "pulled toward the long-run rate" rule scored 3.7% better, but almost all of that gain came from one episode, the recovery after 2008. Regional pooling scored about 1% better (0.332 against 0.336), a gap within chance. The simpler flat rule was kept.
- A second test inside Wisconsin (places, origins 2019–2022) also picked the 3-year average over 1-, 2-, 4- and 5-year averages and trend versions.

### The range

**Low = central × 0.456. High = central × 1.765.** Aimed to hold the actual result 90% of the time.

- **How it's built:** replay the 3-year rule for every state and every start year 1992–2020. Compare each forecast with what was actually permitted. Take the spread of those actual ÷ forecast ratios.
- **Calibration:** the pair of cut-points is the narrowest that holds 90% when each state is left out in turn.
- **Four rounds** compared other range methods: county-level ranges, similar-state ranges, and a machine-learning (LASSO) range. Each round was pre-registered and audited. The simple all-states range was kept: it is near 90% and its width is steady.

**Track record** (each state's range built without that state):

| Forecasts made | Other 50 states | Wisconsin |
| --- | --- | --- |
| 2009–2020 | 88.3% of 600 checks (90% within noise: bootstrap 76.8–98.3%) | 12 of 12 |
| 2005–2008 (run-up to the 2008 crash) | About 2% of 200 checks | 0 of 4 |

- **Honest caveat:** no method tested foresaw the 2008 crash. The range covers normal ups and downs, not a crash.

### Things we tested and dropped

| Idea | Result | Why dropped |
| --- | --- | --- |
| Fix Milwaukee with the city property file | Raised Wisconsin by 5,852 homes (version 4) | City data, which no other state can repeat the same way |
| Raise places whose ACS new-home count beats their permits | +548 homes (0.5%); test coverage 90.0% → 90.4% | Little effect; no published precedent |
| Census as published | Kept | Same as AEI and Brookings practice |

## 4. How we apply it to Wisconsin

| Step | Result |
| --- | --- |
| Average yearly permits, 2023–2025 (Census state file) | 23,630 homes a year |
| × 5 years | **118,148 homes, 2027–2031** |
| Range: × 0.456 and × 1.765 | **53,834 to 208,537** |

**By building size** (2027–2031):

| Building size | Homes |
| --- | ---: |
| 1 home | 62,915 |
| 2 homes | 7,780 |
| 3–4 homes | 642 |
| 5+ homes | 46,812 |
| **All** | **118,148** |

- **Views by place and county:** each place gets its share of 2023–2025 Census permits, so places always add up to the state total.
- **Each reform scenario starts here.** It estimates extra homes on top of this baseline.

## Limits to state

- **Milwaukee is likely undercounted by Census.** Census shows no apartment buildings in 2020, 2023 and 2025. Milwaukee's own records suggest roughly 3,500–4,000 more homes over five years, about 3% of the state total. This is a rough development check, not a tested number. Massachusetts found the same kind of Census undercount (about 2,300 homes a year, 2013–2017).
- **Permits are not completions.** Some permitted homes are never built, and the count leaves out conversions and additions.
- **The range was tested on state totals only.** Place and size ranges reuse the same multipliers.
- **No crash foreseen.** See above.

## Replicating in another state

Change one state code. Every input is a national Census file, and the range already comes from all states.
