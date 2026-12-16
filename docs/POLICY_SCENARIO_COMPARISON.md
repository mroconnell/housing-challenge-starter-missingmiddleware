# Policy Scenario Comparison

Missing Middleware: statewide housing reforms in Wisconsin. Every result is a total for the first five years after the law takes effect (Years 1 to 5). Each law takes effect on 1 January of Year 1; in this run, Year 1 is 2027. Methods, tests and every assumption are in the [Model and Assumptions Overview](paper/MODEL_AND_ASSUMPTIONS_OVERVIEW.md). The earlier, longer version of this document, with the dated history of each choice, is in git history.

# Scenarios Addressed

We compare Wisconsin's current law (the baseline) with three statewide reforms. Each reform is written as a state law. Each counts homes in building permits issued.

| Scenario | The modeled state law | What we count |
| --- | --- | --- |
| Current law (baseline) | No change to state law | All homes in building permits, as the Census Building Permits Survey counts them |
| Accessory dwelling units (ADUs) | Every lot with a single-family home may add one ADU, attached or detached, by ministerial approval. Cities must allow ADUs of up to at least 600 square feet, with no extra parking. | ADU permits |
| Middle housing | Two to six homes are allowed on every parcel now limited to one house, up to three stories. | Extra homes in buildings of 2 to 4 units |
| Transit-oriented development (TOD) | By-right apartment districts on over 15% of the lot acres within ¼ mile of qualifying rail, streetcar and commuter rail stations. The district allows up to 85 feet (7 stories) and has no parking minimums. | Extra homes near qualifying stations |

We also studied parking requirement reduction. We do not model it, because every test we ran was too noisy to tell whether it adds or removes homes. We did not study development fee reduction.

# Ranking of Results

The table ranks the three reforms by their modeled effect on homes permitted, compared with current law. Each projected range is set wide enough to catch the real answer 9 times out of 10, based on how results varied across real places. The ranges are not added together, because the reforms overlap.

| Rank | Scenario | Projected range, Years 1 to 5 | Share of the baseline (118,148 homes) | Confidence | How the range was set |
| --- | --- | --- | --- | --- | --- |
| — | Current law (baseline) | 53,834 to 208,537 homes (central 118,148) | — | Medium. The range is wide because past five-year periods varied widely. | Forecasts of 50 states and DC from their own past years: 88.3% of 600 tests fell inside the range. |
| 1 | ADU law | 8,674 to 21,328 ADU permits | 7.3% to 18.1% | Medium to high that the law adds homes. The size is uncertain. | The model predicted 6 statewide-law states it had not seen. 5 of the 6 fell inside the range. |
| 2 | Middle housing | −482 to +4,515 extra homes | −0.4% to +3.8% | Low. The range includes zero. | The same method run on groups of states that passed no law. |
| 3 | TOD | 493 to 2,157 extra homes | 0.4% to 1.8% | Medium that the law adds homes near stations. The total is small. | The same method run on stations that got no rezoning. |

Two cautions apply to the ranking. First, ADU permits are not the same unit as homes in the Census count. The Census misses many ADUs, so part of the ADU range is homes that the baseline would never show. Second, the middle housing range overlaps both TOD and ADU ranges at its low end. We can say the ADU law is likely to add the most homes. We cannot say with confidence whether middle housing or TOD adds more.

# What Drives the Differences

**ADUs: a large effect, measured directly in seven states.** Seven states have statewide ADU laws and publish ADU permit counts: California, Washington, Oregon, Massachusetts, Rhode Island, Maine and Utah. We measure ADU permits per 1,000 single-family homes in each state after its law, and apply that rate to Wisconsin's 1,839,569 single-family homes. Three things drive the size. First, Wisconsin has many single-family lots, and the law reaches all of them. Second, the effect builds up: Years 1 to 3 reach about 60%, 77% and 80% of the full yearly rate. Third, states differ a lot. A Wisconsin that adopts ADUs like Oregon and Rhode Island would permit about 11,152. One like California would permit about 20,441. The spread between these states sets most of the range.

**Middle housing: a small, uncertain effect.** Four states have statewide middle housing laws: Oregon, California, Maine and Vermont. We compare homes in 2 to 4 unit buildings in their places with similar places in the same region, before and after each law. The four states' average effect, applied to Wisconsin, is about 1,570 extra homes. The effect is small for three reasons. These laws are recent, so we see at most four years of results. Small multi-unit buildings are slow to plan and finance. And in the first year, building in these homes dipped in Oregon and California. When we ran the same method on 10,000 groups of states with no law, the real result was larger than most of them, but not by enough to rule out chance. So the range includes a small loss.

**TOD: a real effect on a small amount of land.** Eleven places rezoned land near rail stations, and we measured the extra homes permitted near those stations compared with similar stations that were not rezoned. The rate is about 34 extra homes per 100 lot acres per year. The effect per acre is large. But Wisconsin has few qualifying stations: The Hop in Milwaukee, the Kenosha streetcar, and Metra's Kenosha station. Only about 770 lot acres lie within ¼ mile of them. Bus stops do not qualify, including bus rapid transit. This small land base, not a weak effect, is why the TOD total is the smallest.

# Which Assumptions Matter Most

The table lists the assumptions that move each result the most. Each row changes one assumption and shows the new result.

| Reform | Assumption changed | Result, Years 1 to 5 | Main result |
| --- | --- | --- | --- |
| ADU | No slow start: the full effect from Year 1 | 16,286 | 13,601 |
| ADU | Do not scale up states' counts for towns that did not report | 11,796 | 13,601 |
| ADU | Leave California out of the typical rate | 12,432 | 13,601 |
| ADU | Predict Wisconsin from California's cities only | 2,760 | 13,601 |
| Middle housing | Leave one law state out (each in turn) | 788 to 1,984 | 1,570 |
| Middle housing | Add townhouses and split-lot homes | 3,854 | 1,570 |
| Middle housing | Use Census filled-in permit counts, not reported counts only | −382 | 1,570 |
| TOD | A district on 10% or 25% of the land, not 15% | 1,092 or 2,729 | 1,318 |
| TOD | Leave one place out (each in turn) | 972 to 1,576 | 1,318 |
| TOD | Count bus rapid transit stops at the rail rate | 9,739 | 1,318 |

One change could flip the ranking of middle housing and TOD: counting bus rapid transit stops as qualifying stations. That one change would raise TOD to about 9,739 homes, above every middle housing estimate. We do not count bus rapid transit, because none of the places we studied rezoned around bus stops, so we have no measured effect for them. No single change we tested moves the ADU result below the TOD or middle housing results, except a model fitted on California cities alone. That model predicted Maine about three times too low, so we do not use it.

# What the Tool Cannot Say

- **It cannot say how many homes will be finished.** Every result counts homes in permits issued. Some permitted homes are never built, and others are finished after Year 5.
- **It cannot add the reforms together.** They overlap. TOD homes are part of the all-homes count. ADUs on lots near stations could fall under two laws at once.
- **It cannot say whether new homes are moved from somewhere else.** We found no drop in building just outside the rezoned station areas. We cannot rule out moves across a whole region.
- **It cannot say what happens after Year 5.** Middle housing and TOD effects may grow later. The middle housing range may narrow as more years of data arrive from the four law states.
- **It cannot predict a single place.** Results for counties, municipalities and legislative districts share out the statewide result. They are not forecasts for one lot or one neighborhood.
- **It cannot say how prices or rents will change.** The tool counts homes, not prices.
- **Over-reading the middle housing result would be a mistake.** Its range includes zero. The evidence does not yet show whether the law changes the number of homes in small multi-unit buildings, though most of the range is above zero.
