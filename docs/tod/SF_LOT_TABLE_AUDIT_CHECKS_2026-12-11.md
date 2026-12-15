# SF lot tables: answers to the audit's 4 checks (2026-12-11, before any effect)
# SF lot tables: 4 audit checks

## 1. Comparison size (comparison lots, 0-1/4 mile)
- **SF:** Balboa 5,023; Glen Park 3,403.
- **Originals:** Austin 7; Portland 502; Othello and Mount Baker 1,589; SLC 2,394; Saint Paul 2,573; Charlotte 4,663; Denver 9,808; Chicago 27,297; Philadelphia median 25,465; New York median 193,728.
- **Same screen?** No. The originals drop only stations near another lot-model case's upzoned land inside the window:
  - cluster_north.py, lines 244-251 and 463;
  - nyc_phl.py, lines 12-15.
- cluster_west.py stops() (lines 156-163) drops none. So SF's screen is stricter.
- **Limit:** SF's kept comparison stations (10 Balboa, 8 Glen Park) cluster in the south-west: West Portal, Forest Hill, Ocean/Junipero Serra, Church St J.

## 2. Unscreened years
- **Correction:** zoning snapshots start in 1998, and the screen uses 2002->2014 (Balboa) and 2005->Jan 2015 (Glen Park). So pre-2009 zone changes are screened.
- **Still unscreened:** height-only changes before 2009 (height snapshots start then), and Glen Park's 2015-17 years.
- **No scripted plan layer with adoption years.** DataSF "Planning Areas" (bkzf-eahq) has boundaries but no dates.
- **Runner:** `--drop-stations "Church St"` writes candidates/variants/lots_<case>__no_churchst.parquet, which no glob reads. Built: comparison ¼-mile lots 3,748 (Balboa, 8 stations) and 2,857 (Glen Park, 7 stations).

## 3. Balboa 14 vs 24
- **24:** upzoned lots within 402 m of BART by straight distance (share check).
- **14:** nearest-station assignment, the builder's rule for the originals. 11 of the 24 lie nearer Muni San Jose & Ocean (221-370 m from BART), a comparison station that is left out, so they drop. 13 stay in the reform ¼-mile band, plus 1 farther out.
- **Not a bug:** parcels and condo footprints are identical. The model uses 14, consistent with 2.66% = 13/489.
- **Option:** cluster_west's rule would make San Jose & Ocean a reform station.

## 4. Roll gaps and clipping (after fill; rebuilt 2026-12-11)
- **Fill (owner OK):** lots missing from the case's roll are filled from the nearest other roll years by script (FILL_YEARS in cluster_sf.py). Citywide lot counts:
  - Balboa: 960 missing in 2008; 0 filled from 2007; 275 from 2009; 685 still missing.
  - Glen Park: 8,304 missing in 2011; 7,131 filled from 2010; 61 from 2012; 1,112 still missing.
- **Still no roll, lots in the tables** (bands ¼ / ¼-½ / ½-1 mile):
  - Balboa 49, all comparison: 16 / 15 / 18. 0 had new homes before, 1 after (lot counts).
  - Glen Park 42: comparison 5 / 13 / 16; reform 3 / 1 / 4. 4 had new homes before, 0 after.
  - No-Church variants: Balboa 24, Glen Park 37.
- **Clipped census blocks:** unchanged at Balboa 23 blocks / 2,462 homes and Glen Park 16 / 2,204 homes (citywide, not by group). Same repair as Austin (cluster_west.py build(), clip at 0).
- **Rebuilt:** both candidate tables and both no-Church variants. Lot counts by group and band are unchanged; implausible lots 0.

## Jobs
- None running. Main tables rebuilt, lots unchanged.
- Nothing committed.
