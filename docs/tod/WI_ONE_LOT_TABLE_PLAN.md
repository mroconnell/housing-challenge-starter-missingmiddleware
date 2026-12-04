# TOD: one Wisconsin lot table for every place with qualifying stops (DRAFT plan, not locked)

Status: draft for Ryan, 2026-12-04. This would change the tool's TOD numbers, so nothing reaches the tool without
Ryan's OK.

## 1. Why

Today the Wisconsin land is measured two ways:

- The detailed lot table (`build_tod_station_wisconsin.py`) covers only the cities of Milwaukee and Madison: 4,874 lot
  acres within ¼ mile of rail and rapid stops (stacked condo land counted once).
- The other places (Wauwatosa, Kenosha, Shorewood Hills, Sun Prairie, Burke, Blooming Grove) are added by a ratio from
  a coarser stop-area table (`reference/tod_station_areas.csv`): all places 6,394 acres ÷ Milwaukee and Madison 5,212
  acres = 1.227.

The two tables do not measure Milwaukee and Madison the same way (4,874 vs 5,212 acres). The tool uses
4,874 × 1.227 = about 5,981 acres in effect, while the stop-area table says 6,394. Ryan (2026-12-04): one method is
cleaner.

## 2. The change

- Build the same lot table for every Wisconsin place with land within ¼ mile of a rail or rapid stop, with the same
  rules as the Milwaukee and Madison table:
  - lot outlines from the statewide parcel file (V12, already on disk for Dane, Kenosha, Milwaukee, Waukesha and other
    counties);
  - homes from assessor records where they exist, else the 2020 census block's homes spread by lot area;
  - stacked condo outlines counted as one lot.
- Sum the lot acres within ¼ mile directly. The ×1.227 factor goes away.
- Where homes land: each place's share of those acres, from the same table.

## 3. Checks (fixed now)

- Milwaukee and Madison acres must equal today's 4,874 (same rules, same data). A difference is a bug.
- Each other place's acres next to its stop-area figure, with any gap over 10% explained.
- Report the central line before and after, in extra homes over Years 1–5. Expected size of the change: up to about
  +7% if the other places' acres match the stop-area table (6,394 ÷ 5,981), but it depends on how much land the
  other places lose to condo stacking and public land.

## 4. Data and rules

- No new download: V12 county files, census blocks and the stop list are on disk and fetched by script.
- No parcel ids or owner names leave the local table; only acres by place are committed.

## 5. Time

A few hours to build and check; then a decision from Ryan on whether the tool takes the new acres.
