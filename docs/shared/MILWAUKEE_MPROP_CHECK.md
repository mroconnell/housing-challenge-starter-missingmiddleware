# Check: Milwaukee apartment fix (baseline step 3a)

Check only, 2026-12-09. No baseline or tool file was changed. Ryan's question: do the city property file and Census count the same way, and is the one-year shift right?

## Short answer

- The one-year shift is right for most lots.
- Big buildings often take two years.
- The fix counted things that are not homes.
- Parking stalls and hotel rooms were counted.
- One building was counted twice.
- Small duplex lots were counted as apartments.
- A few conversions were counted as new.
- Condos are not a real gap.
- Net effect on the central: small, about −400 to +800 homes.

## What was done

- Matched the city permit file to the property file (MPROP), lot by lot, by street address.
- Permit file: data.milwaukee.gov "buildingpermits", June 2015 to June 2026, downloaded 2026-12-09.
- Property file: MPROP, 2026 assessment, downloaded 2026-12-09.
- Looked at every lot with 3+ homes built 2015–2026.
- Checked unclear lots by hand on the web.
- Re-ran the baseline build in a scratch folder only.

Limits of the permit file:

- It has no home counts. Homes come from MPROP.
- It has no parcel number. The match is by address.
- It misses most permits before 2017.
- 48 of 65 apartment lots built 2018–2026 matched a permit (74%). The other 17 lots (1,279 homes) use year built minus one.

## 1. Lag from permit to year built

Lots with a matched new-building permit issued 2017–2023. A lag of 1 means year built is one year after the first permit.

| Lag (years) | Lots under 100 homes | Lots of 100+ homes |
| --- | --- | --- |
| −1 | 1 | 0 |
| 0 | 7 | 1 |
| 1 | 23 | 5 |
| 2 | 4 | 5 |
| Total | 35 | 11 |

- Typical lag: 1 year (28 of 46 lots).
- Lots of 100+ homes: half take 2 years.
- So the fix moves big buildings one year too late.
- Over several years this mostly evens out.

## 2. Lots with several buildings

MPROP gives one home count per lot. Census counts each building.

| What | Lots | Homes | Effect |
| --- | --- | --- | --- |
| Lots of one- and two-family houses (mostly Westlawn) | 20 | 98 | Counted as 3+ unit buildings. Census already counts them as 1- and 2-unit buildings, so they were counted twice. |
| One building split over two lots (1132–1146 E North Ave, 91 homes) | 1 extra lot | 91 | Counted twice. |
| Eight 5-story buildings on one lot (Becher/Lincoln, Bear Development, 576 homes) | 1 | 288 so far | Census counts eight buildings; all are 5+, so the size class is right. MPROP shows only the first 288 homes. |

## 3. Conversions

Census leaves out conversions. MPROP usually keeps the original year built, but not always.

- 23 large conversions (permit adding homes, $1 million or more) since 2017.
- 21 kept the old year built. They were correctly left out.
- 2 had year built reset to the conversion year: Phillis Wheatley School (82 homes, 2022) and 37th Street School (49 homes, 2020).
- One more reset found: a 1925 warehouse at 203 N Broadway (10 homes in MPROP, 2019).
- Together: 141 homes wrongly counted as new.

## 4. Phased projects

- 5 lots had new-building permits in 2 or more years.
- Most are a foundation permit, then a full permit.
- This check dates each lot by its first permit.
- Becher/Lincoln: permits December 2023 and May 2024; 288 of 576 homes are in MPROP so far.

## 5. Condos

- No new condo building of 3+ homes since 2015 was found.
- New condos since 2015 are side-by-side pairs and small townhouse rows (95 homes on 55 condo lots).
- So leaving condos out changes little.

## The biggest problem: things that are not homes

The fix reads MPROP's unit field for every lot. For non-housing lots that field holds other things.

| What was counted (year built 2015–2026) | "Units" counted |
| --- | --- |
| Parking garage stalls | 2,923 |
| Hotel rooms | 1,056 |
| Parking lot spaces | 1,020 |
| Self-storage units | 389 |
| Other non-housing (office, bank, shops, schools) | 392 |
| Dorm and fraternity beds | 103 |
| Care-home beds | 33 |
| Rooming-house rooms | 20 |

- This mostly hit 2016 and 2019 (permit years). In the window the tool uses, it is small (63 of 1,811 homes).
- Five apartment buildings filed under a vacant, parking-lot or under-construction code were kept as homes.
- A sixth kept lot, 2830 W Brown St (14 homes, built 2024), may be a treatment centre, so 2024 may be 14 high.

## Milwaukee homes in 5+ unit buildings, by permit year

Homes per year. "Current fix" is what the tool uses now.

| Permit year | Census as published | Current fix | Cleaned, same 1-year shift | Cleaned, dated by matched permit | Same, plus homes still being built |
| --- | --- | --- | --- | --- | --- |
| 2019 | 174 | 1,749 | 513 | 422 | 422 |
| 2020 | not reported | 446 | 414 | 779 | 779 |
| 2021 | 176 | 902 | 631 | 711 | 711 |
| 2022 | 76 | 962 | 722 | 973 | 973 |
| 2023 | not reported | 1,314 | 1,223 | 899 | 1,460 |
| 2024 | 152 | 497 | 442 | 317 (incomplete) | 317 (incomplete) |

- "Cleaned" drops non-homes, the double count, the conversions and the duplex lots.
- "Homes still being built" adds 561 homes permitted in 2023 that MPROP does not show yet: 288 more at Becher/Lincoln, 220 at Rowe MKE (1845 N Water St) and 53 at RW Apartments (2323 N Commerce St).
- Permit year 2024 is incomplete: many of its buildings are not finished.
- Homes in 3–4 unit buildings: the cleaned count is 0 a year in 2023–2024 (the fix used 6 a year).

## Effect on the Wisconsin five-year total (2027–2031)

Homes permitted statewide over five years. Range is the tool's 90% range. Window held at the current 3-year average.

| Way of counting Milwaukee apartments | Milwaukee 5+ homes a year | Central | Range |
| --- | --- | --- | --- |
| Current fix | 905.5 | 124,000 | 56,500–218,865 |
| Cleaned, same 1-year shift | 832.5 | 123,605 | 56,320–218,168 |
| Matched permits, 2023–2024 (2024 incomplete) | 888.5 | 123,885 | 56,448–218,662 |
| Matched permits plus homes being built, 2021–2023 | 1,048 | 124,757 | 56,845–220,201 |
| Census as published (tool's own sensitivity) | 152 | 119,379 | 54,395–210,709 |
| Census state file (bake-off check) | — | 118,148 | about 53,800–208,500 |

- Every cleaned way lands within 1% of 124,000.
- All stay well above Census as published.
- The two Census rows differ by method: the state file uses state totals; the tool's sensitivity sums places.

**A side effect to know about.** The tool picks its averaging window by a held-out test. With a cleaned Milwaukee history, a 5-year average beats the 3-year average, by a hair (0.520 vs 0.526 units of error per unit permitted). Then the centrals become 122,490 (cleaned shift), 123,044 (matched 2023–2024) and 123,442 (matched 2021–2023). The window choice is fragile.

## Not changed

No baseline or tool file was changed. Any change needs Ryan's OK.

## Sources and files

- Script: `scripts/check_milwaukee_mprop_permits.py` (re-runs the match; `--fetch` downloads the two city files to `data/raw/milwaukee_check_2026_12/`).
- Outputs: `reference/milwaukee_mprop_check_parcels.csv` (every lot, with its reason), `_series.csv`, `_lag.csv`.
- MPROP documentation (fall 2024): NR_UNITS is "the total number of dwelling units in all structures"; YR_BUILT is "the most prominent structure"; for hotels it holds rooms and for nursing homes beds.
- Web checks:
  - [Phillis Wheatley School conversion](https://urbanmilwaukee.com/2022/06/03/friday-photos-inside-the-phillis-wheatley-school-redevelopment/)
  - [37th Street School conversion](https://urbanmilwaukee.com/2021/01/15/friday-photos-37th-street-school-finds-new-life/)
  - [203 N Broadway warehouse conversion](https://urbanmilwaukee.com/2019/08/16/friday-photos-behold-the-interlace-lofts/)
  - [1132–1146 E North Ave, one 91-home building](https://biztimes.com/developers-advancing-plans-for-91-unit-apartment-building-in-riverwest-neighborhood/)
  - [Becher/Lincoln, eight buildings, 576 homes](https://urbanmilwaukee.com/2023/09/12/eyes-on-milwaukee-576-unit-apartment-development-wins-key-approval/)
  - [Rowe MKE, 220 homes](https://apartments.com/rowe-mke-milwaukee-wi/e35n0cp)
  - [RW Apartments, 53 homes](https://www.zillow.com/apartments/milwaukee-wi/rw-apartments-i-and-ii/CkktW6)
  - New buildings confirmed: [Stitchweld](https://biztimes.com/weidner-acquires-stitchweld-apartments-in-milwaukee-for-54-3-million/), [Frederick Lofts](https://urbanmilwaukee.com/2015/05/08/friday-photos-the-brewerys-100-unit-frederick-lofts/), [550 Ultra Lofts](https://urbanmilwaukee.com/2020/05/08/friday-photos-five-fifty-ultra-lofts-in-deer-district/), [The Yards](https://urbanmilwaukee.com/2019/07/26/friday-photos-the-yards-building-takes-shape/), [MLK Library apartments](https://urbanmilwaukee.com/2024/02/09/construction-starts-on-long-awaited-king-drive-building/).
