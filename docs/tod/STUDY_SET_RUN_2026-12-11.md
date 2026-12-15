# TOD study-set counted run (2026-12-11)

- **Status (2026-12-14):** set 1 is in the tool. Ryan approved (2026-12-14 19:44 UTC: "the new TOD run is great ... so merge it all"). The post hoc set 3 stays out of the tool.
- **Status before 2026-12-14:** research outputs only.
- **Code:** `scripts/run_tod_study_set_2026_12_11.py` (subcommands `prep`, `sens`, `fakes JOB`, `report`).
- **Austin swap wired by an explicit option:** `--austin-lots-dir` in `scripts/run_tod_station_model.py` and `scripts/run_tod_fake_stops.py`. The old Austin file is untouched.
- **Fake stops:** 10,000 sets, seed 20261207. The shared city draw is primary.
- **Tool units:** "WI homes" means extra homes near stops, Wisconsin, Years 1–5.
  - WI homes = effect per 100 lot acres a year × 4,874.1 ÷ 100 × 5 × 1.2269 (× 299.00).
- **Effect unit:** "per 100 ac" means extra homes permitted per 100 lot acres a year, ¼-mile band.
- **Range:** the real result minus the fake 95th percentile, to the real result minus the fake 5th. In WI homes.
- **Smallest detectable:** 2.486 × the standard deviation of the fake averages.
- **Rank:** fake sets at or above the real average, out of 10,000.

## Decisions fixed before the run

- **Counted path:**
  - R1–R4 are on. No AI-helper rows are used.
  - New York and Philadelphia apply only "rule" rows. The 43 AI-helper Philadelphia rows are dropped.
- **Austin:** the city land-use swap (`candidates/austin_swap`).
- **Charlotte:** its live counted tables.
  - Checked once: the licensed fallback copy gives identical results.
  - All bands, effects and home totals match; the largest difference is 0.
- **San Francisco primary has no shared-station rule.** Santa Rosa is kept in both cases (`variants/*__santarosa_in`).
  - This follows Ryan's ruling at 20:58 UTC, made before the run: "for the SF places, I think we should treat them the same as the others."
  - The rule-on build is a sensitivity.
- **Seattle Roosevelt:** the existing candidate table (`candidates/lots_seattle_roosevelt_2012.parquet`).
- **One place each:** Seattle (Mount Baker, Othello, and Roosevelt in set 3) and San Francisco.
  - Each is one unit in leave-one-out.
  - Each is one city order in the fake draws.
  - In set 3, each is one place effect: the mean of its cases.
- **Set 1 keeps the locked layout:** 11 slots, with Mount Baker and Othello as separate slots. Its leave-one-out drops Seattle as one unit; the old version is shown beside it once.

## 1. Headline

| Set | Places (slots) | Central, per 100 ac | Central, WI homes | Fake range, WI homes | Smallest detectable, per 100 ac (WI homes; × real) | Rank (fake sets ≥ real, of 10,000) | Reading |
|---|---:|---:|---:|---|---|---:|---|
| 1 PRIMARY: 11 originals | 11 | 34.21 | 10,230 | 3,830 to 16,745 | 32.88 (9,832; 0.96×) | 35 | Stands out from chance, only just |
| 2: without Charlotte | 10 | 34.82 | 10,413 | 3,216 to 17,616 | 36.05 (10,780; 1.04×) | 70 | **Can't tell from the fake stops** |
| 3 POST HOC: + Roosevelt, Balboa Park, Glen Park | 11 | 43.22 | 12,922 | 8,270 to 18,090 | 24.95 (7,460; 0.58×) | 0 | Stands out from chance |
| 1 with no big-lot check | 11 | 35.78 | 10,699 | 3,825 to 18,100 | 35.95 (10,749; 1.00×) | 37 | Can't tell (detectable = effect) |

- **Wording rule (STUDY_SET_TERMS_PLAN):** when the detectable size is above the effect, write "can't tell from the fake stops", not "no effect".
- **Set 2 meets that rule.** Its real result is above the fake 95th percentile, but the detectable size (36.05) is above the effect (34.82).
- **Set 1 is just below the line:** the detectable size is 0.96 times the effect.
- **No zero floor.** Every range may go below zero.
- **Charlotte figures (sets 1 and 3):** Charlotte data are CC BY-NC-SA 4.0 (non-commercial, share-alike). Set 2 is the version without Charlotte.
- **Fake median and points:**

| Set | Fake median, per 100 ac | Fake 5th to 95th, per 100 ac | Point, WI homes |
|---|---:|---|---:|
| 1 | −0.57 | −21.79 to 21.40 | 10,401 |
| 2 | −0.43 | −24.09 to 24.07 | 10,540 |
| 3 | 1.08 | −17.28 to 15.56 | 12,599 |

- **Beside it:** until 2026-12-14 the tool showed 10,028 (4,184 to 16,288). This run gives 10,230 (3,830 to 16,745), which the tool shows since 2026-12-14.

## 2. Place effects (per 100 ac)

| Place | Set 1 | Set 3 |
|---|---:|---:|
| New York (21 of 23 rezonings with an effect) | 19.58 | 19.58 |
| Philadelphia (64 of 83) | 47.43 | 47.43 |
| Chicago 2015 | 6.57 | 6.57 |
| Denver 2018 | 124.01 | 124.01 |
| Portland 2020 | −32.76 | −32.76 |
| Salt Lake City 2010 | 48.12 | 48.12 |
| Saint Paul 2011 | 15.02 | 15.02 |
| Charlotte 2019 (CC BY-NC-SA) | 28.10 | 28.10 |
| Austin 2009 (swap) | 23.16 | 23.16 |
| Seattle Mount Baker 2014 | 75.59 | in Seattle |
| Seattle Othello 2012 | 21.54 | in Seattle |
| Seattle (Mount Baker, Othello, Roosevelt) | not used | 191.88 |
| San Francisco (Balboa Park, Glen Park) | not used | 4.29 |

**Each new case's own effect (post hoc, per 100 ac):**

| Case | Effect | Label |
|---|---:|---|
| Seattle Roosevelt 2012 | 478.51 | "Effect already seen before coding." |
| SF Balboa Park 2009 | 10.63 | Small district (104 reform-area lots): noisy |
| SF Glen Park 2012 | −2.06 | Small district (55 reform-area lots): noisy |

**Seattle Roosevelt:**
- Rail opened in October 2021, after the whole window. Coding test 7 as "yes, a trait" is a judgment.
- On completion years (the `completed` dates mode) its effect is 241.61.
- The 275.7 seen earlier (CAUSAL_FRAMEWORK_PLAN) came from a different method.
- R1–R4 change nothing there.
- Roosevelt alone drives set 3. Without it (Seattle = Mount Baker and Othello), set 3's central would be 30.19 per 100 ac (9,026 WI homes).

**SF Glen Park:** 30 lots are labelled "height cut, density cap removed". Their upzone rests on the 1,000 square feet per home convention, fixed in advance.

**No special weighting** was added after the fact.

## 3. Leave-one-out by place (central, WI homes)

| Left out | Set 1, Seattle one unit | Set 1, old (every slot) | Set 3 (post hoc) | Set 2 |
|---|---:|---:|---:|---:|
| New York | 10,668 | 10,668 | 13,629 | 10,919 |
| Philadelphia | 9,835 | 9,835 | 12,796 | 9,994 |
| Chicago | 11,057 | 11,057 | 14,018 | 11,351 |
| Denver | 7,545 | 7,545 | 10,506 | 7,450 |
| Portland | 12,232 | 12,232 | 15,193 | 12,658 |
| Salt Lake City | 9,814 | 9,814 | 12,775 | 9,971 |
| Saint Paul | 10,804 | 10,804 | 13,765 | 11,071 |
| Charlotte | 10,413 | 10,413 | 13,374 | not in set |
| Austin | 10,561 | 10,561 | 13,522 | 10,800 |
| Seattle (one unit) | 9,276 | not used | 8,477 | 9,386 |
| Mount Baker alone | not used | 8,993 | not used | not used |
| Othello alone | not used | 10,609 | not used | not used |
| San Francisco | not in set | not in set | 14,086 | not in set |
| **Range** | **7,545 to 12,232** | **7,545 to 12,232** | **8,477 to 15,193** | **7,450 to 12,658** |

## 4. Fake draw comparison (main version, all slots)

| Set | Draw | Fake range, WI homes | Smallest detectable, per 100 ac (× real) | Rank (of 10,000) |
|---|---|---|---|---:|
| 1 | Shared city draw (primary) | 3,830 to 16,745 | 32.88 (0.96×) | 35 |
| 1 | Independent draw (former method, post hoc) | 4,396 to 16,491 | 30.36 (0.89×) | 6 |
| 1 | Shared, Seattle by the old 10-station joint draw (once) | 4,309 to 16,419 | 30.73 (0.90×) | 13 |
| 2 | Shared (primary) | 3,216 to 17,616 | 36.05 (1.04×) | 70 |
| 2 | Independent (post hoc) | 3,977 to 17,268 | 33.30 (0.96×) | 16 |
| 3 | Shared (primary) | 8,270 to 18,090 | 24.95 (0.58×) | 0 |
| 3 | Independent (post hoc) | 8,924 to 17,844 | 23.02 (0.53×) | 0 |

- **Draw label (FAKE_STOPS_PLAN section 11):**
  - Nested draws make fake reform sets overlap more than real ones (in New York, 57 of 158 real reform stations are shared).
  - So the shared draw is probably a little wide (conservative), and the independent draw a little narrow. The truth lies between.
- **The old Seattle joint draw still runs:** `run_tod_fake_stops.seattle_joint`. It is shown once above.
- **Set 3, independent draw:** every case is drawn on its own, including the three Seattle cases.
- **Set 1 checks, shared draw:**

| Check | Fake range, WI homes | Smallest detectable, per 100 ac | Rank (of 10,000) |
|---|---|---:|---:|
| Matched land | 3,923 to 16,652 | 32.52 | 43 |
| Spillover screen | 3,832 to 16,741 | 33.00 | 36 |
| Without Austin (real 35.32) | 3,688 to 17,398 | 34.83 | 46 |
| Seattle merged into one slot (real 32.78) | 4,742 to 15,662 | 27.75 | 3 |

- **Set 3 spillover scope:** for the merged Seattle and San Francisco places, the screen uses every case's reform stops. Set 3 ran only the main version.

**Redraw counts.** Over 10,000 sets, no draw failed and no slot was empty.

| Job | Redraws |
|---|---|
| Set 1, shared | New York 49; Seattle 279 |
| Set 1, shared, matched land | New York 23; Portland 34; Salt Lake City 46 |
| Set 1, shared, spillover | Portland 1,268; Seattle 275; Salt Lake City 85; New York 31 |
| Set 1, independent | Seattle joint 425; New York cases 63; Mount Baker 32; Othello 22 |
| Set 1, old Seattle joint | Seattle joint 588; New York 58 |
| Set 2, shared | New York 82; Seattle 272 |
| Set 3, shared | Seattle 2,780; New York 59 |
| Set 3, independent | Roosevelt 2,758; Seattle joint 465; Mount Baker 265; Othello 241; New York cases 61 |

- **Full counts:** `reference/tod_run_2026-12-11_fake_stops_draw_counts.csv`.

## 5. Changes since the 2026-12-07 lock (set 1 central)

| Step | Central, per 100 ac | WI homes | Change, WI homes | Places that moved (per 100 ac) |
|---|---:|---:|---:|---|
| Locked 2026-12-07 | 33.5373 | 10,028 | not applicable | not applicable |
| Lock recomputed today (AI-helper rows, all 43 Philadelphia rows, old Austin) | 33.5373 | 10,028 | 0 | none |
| + R1–R4 replace the AI-helper rows | 34.2825 | 10,251 | +223 | Denver 115.42 to 124.01; Chicago 6.71 to 6.57; Charlotte 28.36 to 28.10 |
| + 43 Philadelphia AI-helper rows dropped | 34.2765 | 10,249 | −2 | Philadelphia 47.49 to 47.43 |
| + Austin swap = **new central** | **34.2136** | **10,230** | −19 | Austin 23.85 to 23.16 |

- **Other data changes: none found.** Today's data reproduce the lock exactly.
- **Order check:** the Austin swap alone on the lock gives −19 too.
- **The value seen before the run (FAKE_STOPS_PLAN section 12):** 34.2765, which is the step after dropping the 43 rows, before the Austin swap.
- **Seattle is unchanged by R1–R4.** The AI-helper rows there changed nothing at ¼ mile either.

## 6. No-check version (set 1)

| Version | Central, per 100 ac | WI homes |
|---|---:|---:|
| Counted check (R1–R4 + New York / Philadelphia rule rows) | 34.21 | 10,230 |
| No big-lot check at all | 35.78 | 10,699 |
| No check, old Austin (plan v3 said 10,717) | 35.84 | 10,717 |

- **What the check changes:** −469 WI homes.
- **Per place:** `reference/tod_run_2026-12-11_no_check_by_place.csv`.

## 7. Sensitivities (central)

| Sensitivity | Set | Per 100 ac | WI homes | Note |
|---|---|---:|---:|---|
| Primary | 1 | 34.21 | 10,230 | |
| Shared-station rule on the originals (TOD_SHARED_STATION_RULE=1) | 1 | 32.71 | 9,781 | See below |
| Austin full city | 1 | 34.21 | 10,230 | Austin unchanged (23.16) |
| Primary (post hoc) | 3 | 43.22 | 12,922 | |
| SF: shared-station rule on (Santa Rosa out of both) | 3 | 43.27 | 12,939 | Balboa 12.73, Glen Park −2.88; SF 4.93 (primary 4.29) |
| SF: Church St comparison stations dropped | 3 | 43.17 | 12,907 | Balboa 9.91, Glen Park −2.44; SF 3.74 |
| SF: nearest-station reform rule only | 3 | 42.61 | 12,741 | Balboa −1.88, Glen Park −2.88; SF −2.38 |
| Shared-station rule everywhere (originals and SF) | 3 | 39.52 | 11,817 | |
| Austin full city | 3 | 43.22 | 12,922 | |

**Shared-station rule on the originals:**
- New York goes from 19.58 to 9.81 (19 rezonings with an effect).
- Philadelphia goes from 47.43 to 3.52 (25 rezonings).
- Mount Baker goes from 75.59 to 120.14, and Othello from 21.54 to 14.16.
- 2 New York and 39 Philadelphia rezonings lose every reform station.
- 69 New York and Philadelphia rule rows sat on lots the rule dropped, so they are lost.

**How the rule was run:**
- Tables were rebuilt with `TOD_SHARED_STATION_RULE=1` into `data/processed/tod_station_area/run_2026-12-11/shared_station_rule/`.
- The builder has no `--shared-station-rule` flag; the environment variable alone sets the rule.
- The rule rows were carried over to the rebuilt tables by lot point.

**Austin full city:** its comparison lots within ¼ mile have no new homes in either window, so the Austin effect does not move.

**SF variants:** rebuilt with the rule off, as new files `variants/*__no_churchst__santarosa_in` and `*__nearest_only__santarosa_in`.

## 8. Lot share vs acre share (for the How sure page)

- **File:** `reference/tod_run_2026-12-11_lot_vs_acre_share.csv`. It holds the existing rows plus the new ones; the original file is unchanged.
- **Measure:** reform minus comparison, ¼-mile band.

| Place | Lot share | Acre share |
|---|---:|---:|
| Seattle Roosevelt 2012 | 24.2% | 29.4% |
| SF Balboa Park 2009 (primary build) | 0.96% | 1.9% |
| SF Glen Park 2012 (primary build) | 2.8% | 2.4% |
| San Francisco (mean of the two) | 1.9% | 2.1% |
| Austin 2009, city land-use swap (primary) | 26.3% | 41.7% |

## 9. Re-lock

- `scripts/run_tod_fake_stops.py` now reads `SANITY_MEAN = 34.2136` and `CENTRAL = 10_230`.
- The old values are kept as `LOCKED_2026_12_07 = (33.5373, 10_028)`.
- The sanity check needs `--austin-lots-dir`; it passes, and the two fake-stops test files pass.
- These changes and the run outputs are committed in ac5b2d9.

## Labels to carry into Model & Assumptions

1. R1 reads today's use code, not the use in the window years (a convention).
2. Cook County codes come from a secondary copy (Lincoln Institute) of the Assessor's 2018 definitions. The Assessor's PDF refuses scripts.
3. Charlotte (Mecklenburg) has no R1 list, so any hotels or care homes there stay counted.
4. **Shared-station rule:** it was written after the originals' results were known.
   - Under Ryan's 20:58 UTC rulings, no primary build uses it, neither the originals nor San Francisco. So the pooled set now uses one rule.
   - It appears only as labelled sensitivities.
   - Set 3 therefore counts San Francisco's 912 Santa Rosa reform lots in both of its cases.
5. In New York and Philadelphia, a case's effect also picks up nearby rezonings in the same windows. The city mean is a blend, not one reform's effect.
   - Under the shared-station rule, Philadelphia falls from 47.43 to 3.52 and New York from 19.58 to 9.81 extra homes per 100 lot acres a year. So most of Philadelphia's effect sits on lots shared by several rezonings.
   - The total moves only −449 homes, because Mount Baker rises.
   - That rebuild lost 69 rule rows on dropped lots.
   - Show this on How sure, next to this label.
6. The fake-stops draw is shared within each city (primary). The former independent draw is shown once beside it, labelled post hoc.
7. **Value seen before the counted run (FAKE_STOPS_PLAN section 12):**
   - At about 19:05 UTC the sanity check printed 34.2765. This was not a deliberate look.
   - Two choices came after it was seen: Seattle's draw changed to the full city order, and the shared-station rulings were made.
   - Neither depended on which way the numbers moved.
8. Set 3 is **post hoc**. The later-round places were raised after the 11-place results were known.
9. Roosevelt: "effect already seen before coding". Its test 7 coding is a judgment (rail opened after the window).
10. Balboa Park and Glen Park are small districts, so their effects are noisy.
11. **Austin swap:**
    - 2025 land use sets the vacant and public flags, which weight the spread of 2010 census homes (a time mismatch).
    - The old appraisal-district build placed 66 permits by property id, wrongly.
12. Conventions: 1,000 square feet per home, 10 feet per floor and 80% lot coverage.
13. Charlotte is CC BY-NC-SA 4.0 and is shown with and without (set 2).

## Files

- **Reference outputs:** `reference/tod_run_2026-12-11_*.csv`:
  - `headline`, `place_effects`, `leave_one_out`;
  - `fake_stops`, `fake_stops_by_place`, `fake_stops_draw_counts`;
  - `changes_since_lock`, `changes_since_lock_by_place`;
  - `no_check`, `no_check_by_place`;
  - `sensitivities`, `charlotte_fallback_check`, `lot_vs_acre_share`.
- No parcel ids, owners or addresses.
- **Working files:** `data/processed/tod_station_area/run_2026-12-11/`. It holds symlink folders, the shared-station-rule rebuilds and pickles in `work/`.

## Set 3 on hold: Seattle Roosevelt unit check (method written before any further look)

Set 3 is held from any claim to Ryan until this check is settled. Roosevelt alone moves set 3 from 9,026 to 12,922. Its shared draw needed 2,780 Seattle redraws.

**Method, fixed now:**

1. Take Roosevelt's after-window new homes within ¼ mile of the reform stop from the counted lot table (R1–R4 applied).
2. Compare them with an independent scripted count for the same area and years: City of Seattle SDCI permits (data.seattle.gov 76t5-zqzr), new units issued, deduplicated by permit number. Use the same ¼-mile area by lot polygon, and the same window years.
3. Report both counts and their ratio, plus the 10 largest lots by homes, with homes and year only and no ids.
4. **Pass:** the lot table's count is within ±25% of the permit count. This is a convention, set now.
5. **If it fails:** find the cause by script (window years, case year, band edge, unit field). Fix only a cause that is a coding error, and say so.
6. **Roosevelt's case year:** the table uses 2012. Check it against the ordinance date in the coding doc before anything else.
7. **Earlier note:** the earlier round's figures (+79 against about 600–880 units) are recorded as the reason for the check. They do not set its result.

**Added before reading the result (audit, 21:24 UTC):**

8. **Independence:** if Seattle's lot-table homes already come from SDCI permits, this check is not independent. It then tests only placement, de-duplication and window years. The result says which applies.
9. **Denominator:** report Roosevelt's ¼-mile reform and comparison lot acres against a scripted area for the same polygons, since small acreage can inflate the rate as much as a wrong count.
10. **If it fails and no coding error is found:** Roosevelt stays held, set 3 stays out of claims, and this doc says "unit count not confirmed".
11. **Any fix under step 5** is a proposal to the audit before it changes any number.
12. **Terms:** record the SDCI permits terms (76t5-zqzr) under the contest standard.

### Result (run 2026-12-11, 21:25 UTC)

- **Script:** `scripts/check_tod_roosevelt_units.py`. **Output:** `reference/tod_roosevelt_unit_check_2026-12-11.csv` (no ids or addresses).
- **Result: pass.** Ratio 1.21, inside the 0.75–1.25 band. It sits near the upper edge.
- No reform-minus-comparison effect was computed.

**Step 6, case year:**
- Ordinance 123816 took effect 2012-03-02 (coding doc). The table's 2012 is right.
- The after window is 2013–2017 (eff + 1 to eff + 5), so the part-year 2012 is left out.

**Steps 1–4, counts (new homes, after window 2013–2017, lots nearest Roosevelt within ¼ mile):**

| Count | New homes | Source |
|---|---:|---|
| Lot table, counted path (R1–R4 on) | 1,845 | King County Assessor homes; year = permit year |
| SDCI permits, units added | 1,527 | 20 permits issued 2013–2017, point inside one of the lots' polygons |
| Ratio, lot table ÷ permits | 1.21 | 1,845 ÷ 1,527 |

- **Same lots, completion year 2013–2017:** 1,211 homes (diagnostic). The counted path moves projects one year earlier, or to their matched permit year.
- **R1–R4:** one lot changed, R1, after window, −238 homes.
- **De-duplication:** 0 repeated permit numbers.
- **Polygons:** 506 of the 571 lots have a 2016 City parcel polygon. The 65 without one hold 1 counted home.
- **Units by issue year, permits / lot table (counted year):** 2013: 116 / 116; 2014: 461 / 459; 2015: 1 / 79; 2016: 507 / 691; 2017: 442 / 500.
- **Diagnostic, not a rule change:** 127 of the 1,527 permit units are on permits now "Expired". Without them the ratio is 1,845 ÷ 1,400 = 1.32, which would fail. The method counts units issued, so they stay in.

**10 largest lots (counted after-window homes, counted year):** 260 (2014), 235 (2016), 201 (2017), 196 (2014), 188 (2016), 112 (2013), 106 (2017), 80 (2016), 79 (2015), 76 (2016).

**Step 8, independence:**
- The homes come from the King County Assessor, not SDCI. So the count is independent.
- The window years are not fully independent. 1,778 of the 1,845 counted homes (96%) take their year from an SDCI permit within 40 m (`king_permit_years`). The other 67 use year built minus 1.
- So, for years, the check tests placement and matching, not a separate source.

**Step 9, lot acres within ¼ mile (table vs scripted City parcel polygons, 2016 layer, EPSG 5070):**

| Group | Lots | Table acres, all lots | Lots with polygon | Table acres, same lots | Polygon acres, same lots |
|---|---:|---:|---:|---:|---:|
| Reform (Roosevelt) | 571 | 69.24 | 506 | 66.63 | 65.38 |
| Comparison | 1,589 | 579.03 | 1,329 | 453.75 | 466.71 |

- Reform acres agree within 2% (65.38 ÷ 66.63). Comparison within 3% (466.71 ÷ 453.75).
- The denominator is not small by error.

**Step 5:** not needed (pass). No fix proposed. **Step 10–11:** do not apply.

**Step 12, SDCI permits terms (76t5-zqzr), contest standard, read 2026-12-11 21:25 UTC by script:**
- Licence field: "Public Domain" (`PUBLIC_DOMAIN`). Attribution: City of Seattle, SDCI.
- robots.txt: `Crawl-delay: 1`; it bars only `/browse` search pages. The API dataset path is allowed.
- No new permit fetch was needed. The on-disk copy (read 2026-10-27) covers 2013–2017.

**What this does not settle:** set 3 stays post hoc, with its labels. Whether to lift the hold is the audit's call.

### Roosevelt scaling sensitivity (audit, after the hold was lifted)

- **Method:** Roosevelt's after-window homes are divided by k on every one of its ¼-mile lots, reform and comparison. Nothing else changes.
- **No new fake draws** were run. This is a scaling of the central only.
- **Code:** the `report` step of `scripts/run_tod_study_set_2026_12_11.py`.
- **Rows:** in `reference/tod_run_2026-12-11_sensitivities.csv`.
- **WI homes:** extra homes near stops, Wisconsin, Years 1–5.

| Version | Roosevelt effect, per 100 lot acres a year | Roosevelt effect, WI homes | Set 3 central, per 100 lot acres a year | Set 3 central, WI homes |
|---|---:|---:|---:|---:|
| Primary (no scaling) | 478.51 | 143,074 | 43.22 | 12,922 |
| ÷ 1.208 (to the SDCI permit count) | 399.88 | 119,565 | 40.83 | 12,209 |
| ÷ 1.32 (SDCI count without expired permits) | 367.80 | 109,972 | 39.86 | 11,919 |

**Labels:**
- "Passes the unit check near its edge (1.21)."
- "Roosevelt alone moves set 3 from 9,026 to 12,922."
- "Effect already seen before coding."
- **The check is only partly independent.** Homes come from the King County Assessor, but 96% of their years come from SDCI permits within 40 m.
- **The gap sits mostly in 2015–2017.** In 2015 the lot table counts 79 homes against 1 permitted; in 2016, 691 against 507.

**Set 3 status:**
- Set 3 is post hoc and is never the headline.
- Whether to show it is Ryan's call.
