# TOD reform dates: where each one comes from (2026-12-10; report only, no number changed)

## Background

**Ryan's ruling (2026-12-10).** Law timing stays in the model, but the law table must be published and each date cited. Published research is preferred where it exists.

**Audit rules for this table:**
- Where research gives no date, or only a passage date, cite the ordinance or statute itself.
- Each row says which date it holds.
- Any source that differs from the model's date is listed here, not quietly changed.

**How the model uses the dates.** It uses a reform **year**. From that year it builds each place's windows: up to 6 years before the reform and up to 5 after, with the reform year itself left out. That makes the year, not the exact day, the number that matters.

## The 11 places behind TOD's range and central line

| Place | Model year | How the code gets the date | Date type | Primary source | Published research | Differences |
|---|---|---|---|---|---|---|
| New York, 23 rezonings | Per rezoning, 2003–2013 | **Scripted:** the City Planning zoning map amendment layer, effective date per ULURP number | Effective | NYC Department of City Planning, zoning map amendments (open data) | Liao (2026), *Regional Science and Urban Economics* 117, 104188, Table 1 lists the 22 rezonings; the model adds Park Slope (2003) | None known |
| Philadelphia, 83 remapping bills | Per bill, 2013–2020 | **Scripted:** the city's zoning remapping layer, enacted date per bill | Enacted | City Council bills, via the remapping layer | Su, Curran-Groome and Freemark (2026, Urban Institute) study the same remapping. Whether they publish bill dates is not yet checked | None known |
| Chicago 2015 | 2015 | Typed in code | Passage (2015-09-24); in force 2015-11-01 (section 12) | Ordinance SO2015-5334 (City Clerk record; Chicago Councilmatic history) | Freemark (2020), *Urban Affairs Review*, studies this reform | None |
| Charlotte 2019 | 2019 | Typed in code (2019-11-18) | Approval. **Assumption:** effective date = approval date | Petition 2019-102 (City Council decision) | None causal. Thill et al. (2023, NCDOT RP 2020-37) is descriptive | Assumption, not checked against a separate effective date |
| Saint Paul 2011 | 2011 | Typed in code | Adoption 2011-04-20; effective 30 days after publication (section 4); in force 2011-06-04 per the Healthy Corridor for All report (2011) | Ordinance 11-27 (City Council file, Saint Paul Legistar) | Healthy Corridor for All (PolicyLink and partners, 2011) gives both dates | The city's zoning archive first shows the new districts in November 2012. **Model uses 2011 because** adoption and the in-force date are both 2011; the archive date is when the map file was next saved, not when the law bound |
| Seattle, North Beacon Hill and Othello 2012 | 2012 | Typed in code (2012-05-10) | Effective | Council Bills 117375 and 117412 | None found | Case list says adoption 2012-04-02; same year |
| Seattle, Mount Baker 2014 | 2014 | Typed in code (2014-08-02) | Effective (30 days after the mayor signs) | Ordinance 124513, Council Bill 118111, passed 2014-06-23 (City Clerk filing list; Municode ordinance list) | None found | Effective day not yet read from the signed copy; same year either way |
| Denver 2018 | 2018 | **Scripted:** the zoning layer's ordinance year and number (2018, nos. 15 and 17) | Ordinance year | Denver ordinances 15 and 17 of 2018 | None found | Case list says 38th and Blake, 2018-02-12; same year |
| Portland 2020 | 2020 | Typed in code (window years 2014–19 before, 2021–25 after) | Effective 2020-03-01 (one bonus section 2020-06-01) | Ordinance 189805, passed 2019-12-18 (signed ordinance, section 2) | None found | The city's Map App lists the effective date as March 1, 2021; the signed ordinance and the city's own news release say 2020. The model follows the ordinance. See Portland check below |
| Austin 2009 | 2009 | Typed in code | Plan adoption (March 2009, Plaza Saltillo and MLK) | Station area regulating plans; TOD ordinance 20050519-008 (2005) | None found | The 2005 ordinance drew the districts but set no new building rules until each station's plan was adopted. **Model uses 2009 because** the reform area is the land under the first regulating plans, and those plans are what raised the allowed homes |
| Salt Lake City 2010 | 2010 | Typed in code | Effective (2010-08-11) | Ordinance 59 of 2010 (Transit Station Area districts) | None found | None |

## Findings

- **All 11 now have a primary source.** The 4 missing ordinance numbers are found: Chicago SO2015-5334, Saint Paul 11-27, Seattle 124513 and Portland 189805.
- **Research gives the date for 4 of the 11:** New York (Liao 2026), Chicago (Freemark 2020), Saint Paul (Healthy Corridor for All, 2011) and possibly Philadelphia (Su et al. 2026, to check). The rest cite the ordinance, as the audit allows.
- **Already scripted from official data:** New York, Philadelphia and Denver.
- **No model year disagrees with its ordinance.** Every in-force date found falls in the model's year.
- **Two choices for Ryan, both with the model's reason in the row:** Saint Paul (2011 law vs 2012 map file) and Austin (2005 districts vs 2009 plans).
- **One assumption:** Charlotte's effective date equals its approval date.

## Portland check (audit item 1)

- **The model does not use the case list's Portland row.** The station-area code (`scripts/station_cases/cluster_west.py`) builds Portland from:
  - reform area: Better Housing by Design zone changes, from the city's planning layer, filtered to `proposal='bhd'` and adopted, where the new zone allows more homes per acre;
  - windows: 2014–19 before and 2021–25 after, so reform year 2020.
- **Both match Ordinance 189805** (effective 2020-03-01).
- **Where the Central City 2035 row is read:** only by parking-side scripts (`run_parking_t52_events.py`, `build_tod_places_for_parking_2x2.py`) and the census checks, not by the TOD central or range. Central City 2035 is a real, separate 2018 reform, so that row is not wrong; the case list simply has no Better Housing by Design row.
- **Change proposed (not made):** add a Better Housing by Design row to `reference/tod_cases.csv`. No number moves.

## Zoning rule tables (Milwaukee and Madison)

- **Not dates.** They are coded from each city's zoning code: Madison's Zoning District Summary (13 March 2026), and Milwaukee's code chapters through Internet Archive copies.
- **Scripted documents:** both documents are fetched by script (`scripts/fetch_tod_parcels_zoning.py`), and the coded tables are published (`reference/tod_zoning_rules_*.csv`).
- **No published research** codes these tables. They stay cited to the code itself.

## Next

- Ryan to rule on Saint Paul and Austin.
- Then:
  - add the Portland row to the case list;
  - publish one law-dates table, `reference/tod_reform_dates.csv`, with place, date, date type, primary source, research source and difference;
  - have the code read its years from that table.
- Any year change goes to the audit and Ryan first.
