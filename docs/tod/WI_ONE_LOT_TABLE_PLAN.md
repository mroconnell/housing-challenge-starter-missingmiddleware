# TOD: one Wisconsin lot table for every place with qualifying stops (DRAFT plan v2, not locked)

Status: draft for Ryan, 2026-12-04. v2 folds in the audit review
(`audit/tod_shift_and_lot_table_plans_review_2026-12-04.md`). This changes the tool's TOD numbers, so nothing reaches
the tool without Ryan's OK.

## 1. Why

Today the Wisconsin land is measured two ways:

- The detailed lot table (`build_tod_station_wisconsin.py`) covers only the cities of Milwaukee and Madison: 4,874 lot
  acres within ¼ mile of rail and rapid stops.
- The other places (Wauwatosa 614 acres, Kenosha 265, Shorewood Hills 161, Sun Prairie 93, Burke 47, Blooming Grove 2,
  in the stop-area table) are added by a ratio: all places 6,394 acres ÷ Milwaukee and Madison 5,212 = 1.227.

The two tables measure Milwaukee and Madison differently (4,874 vs 5,212 acres). In effect the tool uses
4,874 × 1.227 = about 5,981 acres. Ryan (2026-12-04): one method is cleaner.

## 2. The change: one method, one set of rules

- **Files by place:** Milwaukee keeps MPROP plus the V12 outlines it uses today; Madison keeps the city tax parcels
  plus V9 values. Every other place uses the statewide V12 parcel file for its county (Milwaukee County for Wauwatosa;
  Dane County for Shorewood Hills, Sun Prairie, Burke and Blooming Grove; Kenosha County for Kenosha).
  Same method, different files, so Milwaukee and Madison should keep 4,874 acres.
- **Same exclusions everywhere,** each found the same way in every file:
  - stacked condo outlines counted as one lot;
  - public land, parks and roads: by land-use or property-class code (the V12 codes mapped to the two cities'
    classes, the mapping committed as a small table);
  - lots outside the ¼-mile ring by representative point, as now.
- **Homes:** assessor records where they exist, else the 2020 census block's homes spread by lot area, as now.
- **Result:** acres within ¼ mile summed directly from one table. The ×1.227 factor goes away. Where homes land uses
  the same table.

## 3. Checks (fixed now)

- Milwaukee and Madison: 4,874 acres again. A difference is investigated and reported, not hidden.
- Each other place's acres next to its stop-area figure. Gaps over 10% are explained (10% is a convention).
- Report the central line and range before and after, in extra homes over Years 1–5. Expected size of change: up to
  about +7% if the other places' acres match the stop-area table (6,394 ÷ 5,981); likely less after the same
  exclusions.

## 4. Rebuild from scratch

- Build the table from the fetch scripts on a clean checkout, not from today's `wi_lots.parquet` (restored from a
  backup). This also closes gap 4 of the 2026-12-04 rules check.

## 5. Data and rules

- V12 county files, census blocks and the stop list are fetched by script; V12 is "open and publicly available".
- No parcel ids or owner names leave the local table; only acres by place are committed.

## 6. Time

A few hours to build and check; then Ryan decides whether the tool takes the new acres.
