# Place-level variables used in the parking model tests (inventory, 2026-12-02)

This inventory answers Ryan's question in another thread (2026-12-02 19:58 UTC): which variables can we get the same way in every state? It lists every variable the parking prediction tests used: the all-variables test (55 variables), Test 54's nested screen (about 90 pre-repeal traits) and Test 61 (dose). Across those three tests there are about 125 distinct variables. Many are near-duplicates, built from the same Census tables in different releases.

**Consistent across states** means one public source, measured the same way for every US place:
- **Yes:** national data with one method.
- **Mostly:** national data, but coverage or reporting varies by place or state.
- **No:** hand-coded from local ordinances, so it exists only for places someone coded.

## 1. American Community Survey 5-year estimates: 73 traits (Test 54's set)

- **Source:** Census ACS 5-year detailed tables.
- **Geography:** places and county subdivisions in all 50 states.
- **Consistent:** yes. Small places have wide margins of error. Test 54 used the release ending the year before each repeal, clamped to the 2013–2023 releases.
- **Builder:** `scripts/build_parking_acs_tod_traits.py`.

| Group | Variables | Census tables |
|---|---|---|
| Housing stock (21) | share 1-unit detached, 1-unit attached, 2–4 units, 5–19, 20–49, 50+, mobile/other; built 1980–99, 1960–79, 1940–59, pre-1940; vacancy rate; owner share; median rooms; share 1–3 rooms; share 0–1 bedrooms; share crowded; years since moved in; share moved last year | B25024, B25034, B25002, B25003, B25018, B25017, B25041, B25014, B25039, B07001 |
| Costs (14) | median rent; rent lower and upper quartile; median value; value lower and upper quartile; rent burden 30%+; rent burden 50%+; median rent as % of income; share with mortgage; owner costs (mortgaged); owner costs as % of income; median housing costs; value-to-annual-rent ratio | B25064, B25057, B25059, B25077, B25076, B25078, B25070, B25071, B25081, B25088, B25092, B25105 |
| People and income (22) | household size; median age; share under 18, 18–34, 35–64, 65+; share households with children; share living alone; bachelor's or more; no high-school diploma; median income; per-capita income; income shares under $25k, $25–50k, $50–100k, $100k+; Gini; poverty rate; SNAP share; labour-force participation; unemployment rate; median earnings | B25010, B01002, B01001, B11005, B11001, B15002, B19013, B19301, B19001, B19083, B17001, B19058, B23001, B20002 |
| Cars and commuting (18) | share no vehicle; share 2+ vehicles; vehicles per household; commute: drove alone, carpool, transit, walk, bicycle, work from home; mean commute minutes; commute under 15, 15–29, 30–44, 45+ minutes; leave before 7am, 7–9am, 9am or later; work in home place | B25044, B25046, B08301, B08013, B08303, B08302, B08008 |

The all-variables test also used 26 "A_" items: the same kinds of ACS measures taken from the 2020–2024 release. Examples are rent $2,000+ share, value $500k+ share and people per square mile. They duplicate the table above, except that they come from one fixed release.

## 2. Other national sources: 15 variables

| Variable | Source | Consistent? |
|---|---|---|
| 2010 population (log) | Census 2010 Gazetteer (places, county subdivisions) | Yes |
| Area class (6): main city, secondary principal city, suburb, exurb, outside metro, rural | USDA RUCA codes plus OMB principal-city lists (2013; 2023 as check) | Yes |
| Metro setting | Census CBSA delineation (current) | Yes |
| T1 home value relative to state; T2 income relative to state; T6 value-to-income | ACS (ratios to state) | Yes |
| T3 log density; T5 log land area | ACS population and Census Gazetteer land area | Yes |
| T4 single-family share | ACS B25024 | Yes |
| Job growth | BLS QCEW county employment, 2010–2023 (county level, given to each place) | Yes, at county level only |
| Rent growth | ACS median rent change | Yes |
| V16 share of homes near transit | National Transit Map stops (BTS) plus 2020 Census blocks | Mostly. Stop coverage depends on what each agency reports, and only current stops are available. |
| V19 log "island" acres | 2020 Census blocks | Yes |

## 3. From Census building-permit counts: 4 variables

| Variable | Source | Consistent? |
|---|---|---|
| Permit rate before reform | Census Building Permits Survey, place files | **Mostly.** Some places don't issue permits or are imputed, and some states report through counties or towns. Milwaukee is under-counted. |
| V8 share of permits in 5+ unit buildings before reform | same | Mostly |
| V9 value per permitted unit, relative | same | Mostly |
| V10 permit volatility | same | Mostly |

## 4. Hand-coded reform facts: about 8 variables (not consistent)

These come from reading each place's ordinances. They exist only for places that were coded, mostly reform places, so a model can't use them for every place in another state.

- V1 old apartment minimum and V2 old single-family minimum (spaces per home)
- V11 repeal year; V12 prior partial reform; V13 zoning rewrite at the same time
- V14 the state's share of large cities that had already repealed (derived from the coded list)
- V15 region (text)
- Dose (Test 61): the share of homes covered times the share of the requirement removed

## What tested well

- **Nothing above predicted** which places gained from parking repeal better than one plain average once tested honestly. The tests were Test 54 (about 90 traits with a nested screen) and Test 61 (dose, population, area class).
- **The all-variables test's near-passes** came from one city, San Francisco, and disappeared without it.

## For a cross-state model

- **Sections 1 and 2** (about 88 variables, plus the 26 duplicate items) are the dependable set for any place in any state.
- **Section 3** works for most places, but needs a check on permit coverage state by state.
- **Section 4** does not travel.
