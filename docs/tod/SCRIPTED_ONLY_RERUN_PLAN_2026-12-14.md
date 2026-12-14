# TOD rerun with script-fetched sources only (plan, 2026-12-14)

Locked before running. This file is committed alone, before any result exists.

## Why

- Owner rule (Ryan, 2026-12-14): TOD numbers may use only script-fetched sources.
- Three committed, team-coded inputs are not script-fetched ([TOD_SOURCE_INVENTORY_2026-12-14.md](TOD_SOURCE_INVENTORY_2026-12-14.md), Table 5):
  1. Cook County Assessor class codes (Chicago's rows of `reference/tod_r1_not_homes_codes.csv`);
  2. `reference/tod_zoning_rules_milwaukee.csv`;
  3. `reference/tod_zoning_rules_madison.csv`.
- They must come out of everything the tool counts or shows.

## 1. The R1 code list, row by row

R1 zeroes a big lot's homes when the lot's use value is on its place's list. The list file has 36 rows.

**Where each place's matched value comes from**

| Place (rows) | Value matched on the lot | That value is in | Fetched by | Script-fetched? | Plan |
|---|---|---|---|---|---|
| Cook, for Chicago (10) | Class number, e.g. `225` | Parcel universe (C1) | `station_cases/chicago.py --fetch` | Number yes; **meaning no** | **Remove** |
| Denver (10) | Class name (`D_CLASS_CN`), e.g. `COMMERCIAL-HOTEL` | Denver parcels layer (D1) | `fetch_tod_radius_programs.py` `denver_parcels` | Yes | Keep |
| King, for Seattle (7) | Present-use name (`PREUSE_DESC`), e.g. `Hotel/Motel` | King parcel layer (K1) | `fetch_tod_radius_programs.py` `king_parcels` | Yes | Keep |
| Multnomah, for Portland (7) | Property-code name (`PRPCD_DESC`), e.g. `MOTEL` | PortlandMaps taxlots (PO1) | `fetch_tod_radius_programs.py` `portland_taxlots` | Yes | Keep |
| Mecklenburg, for Charlotte (1) | None: flagged, list empty | — | — | — | No list (as today) |
| Salt Lake (1) | None: no not-homes class, list empty | — | — | — | No list (as today) |

- **Cook:** the parcel file holds only class numbers. What a number means (hotel, rooming house) comes only from the Assessor's definitions PDF.
  - The team read that PDF from a Lincoln Institute copy. The Assessor's own PDF refuses scripts (HTTP 403).
  - So the 10 Cook rows have no script-fetched source.
- **Denver, King, Multnomah:** the matched text is the publisher's own name, in the fetched parcel file itself.
  - Checked 2026-12-14: every one of the 24 names occurs in the fetched file (lots citywide or countywide):

| Place | Name | Lots with it |
|---|---|---:|
| Denver | RESIDENTIAL-NURSING FACILITY | 55 |
| Denver | RESIDENTIAL-BOARDING HOME | 71 |
| Denver | COMMERCIAL-HOTEL (5 codes, one name) | 122 |
| Denver | COMMERCIAL-MOTEL (3 codes, one name) | 20 |
| King | Hotel/Motel | 333 |
| King | Residence Hall/Dorm | 37 |
| King | Group Home | 1,705 |
| King | Resort/Lodge/Retreat | 57 |
| King | Nursing Home | 53 |
| King | Rooming House | 194 |
| King | Fraternity/Sorority House | 49 |
| Multnomah | HOTEL FULL SERVICE/CONVENTION | 61 |
| Multnomah | HOTEL LIMITED SERVICE | 68 |
| Multnomah | HOTEL SUITE/EXTENDED STAY | 15 |
| Multnomah | MOTEL | 84 |
| Multnomah | NURSING CONVALESCENCE | 63 |
| Multnomah | NURSING HOME-RET/RES CARE | 75 |
| Multnomah | ADULT FOSTER CARE | 712 |

- Two notes, not changes:
  - King's cited dictionary (`Lookup.zip`) is not itself fetched by a script. The names it lists are in the script-fetched parcel layer, so R1 does not need it.
  - Which names count as "not homes" is a team choice in every place. The names are script-fetched; the choice is a rule.

**The rule for this rerun**

- **Chicago gets no R1 code list,** the same as Charlotte today.
  - Hotel, dorm or care-home records there stay counted.
  - Chicago stays in the study set. It is not dropped.
- **R2, R3 and R4 are unchanged** everywhere, Chicago included.
- **How:** the rerun driver makes `big_lot_check.r1_values("cook")` return no list. The committed list file and the module are not edited.

## 2. The zoning rule tables: what they feed

Traced every use, 2026-12-14. Readers: `build_tod_station_areas.py`, `run_tod_model.py`, `run_tod_madison_test.py`, `run_tod_lot_model_wisconsin.py` (through `build_tod_station_areas`), and `tests/test_tod_capacity.py`.

**They feed no counted number.** The counted lines use only rule-free land totals:

| Counted input | Value | Built from | Uses the zoning tables? |
|---|---:|---|---|
| Wisconsin lot acres within ¼ mile (Milwaukee and Madison) | 4,874.1 acres | `wi_lots_station.parquet`, column `acres_land` (every lot) | No |
| Statewide scale | 6,394.4 ÷ 5,211.6 = 1.2269 | `tod_station_areas.csv`, column `acres` (every lot, eligible or not) | No |
| Tool factor | 4,874.1 ÷ 100 × 5 × 1.2269 = 299.00 | the two rows above | No |
| Where homes land | each place's share of ¼-mile lot acres | `tod_station_areas.csv` `acres`; `quarter_mile_acres()` | No |
| Training-place effects, fake stops, leave-one-out | per 100 lot acres a year | non-Wisconsin lot tables | No |

- Check: the central's shares by place in `tod_model_by_area.csv` equal the ¼-mile acre shares to 4 decimals (Madison 0.5705 vs 0.5704 from rounding; Milwaukee 0.2446; Wauwatosa 0.0961).
- **The 0.719 suburb scaling** (MODEL_AND_ASSUMPTIONS_TOD section 3) is the coded ÷ fallback capacity ratio. It needs the zoning tables. It is used only in:
  - the per-acre sensitivity "fallback_scaled";
  - the old-law placement what-if.
  - The counted placement passes it in, but lot-acre weights replace the capacity dose, so it has no effect there.

**What they do feed (all what-ifs, checks or earlier methods)**

| Output | How the tables enter | Tool screen |
|---|---|---|
| "Homes placed as under the broader law" | old law's added floor area by district | How sure, where-homes-land what-ifs |
| Per-acre method A totals (three lines) and Wisconsin-measured r, uncapped and capped | eligible acres and added floor area | How sure, per-acre paragraph |
| Madison overlay test: prediction, measured result, years chart | eligible overlay land; overlay's added floor area | Checks screen, Madison test card |
| Madison share ("about x% of homes on overlay lots") | eligible overlay land | How sure, Madison share paragraph |
| Former central: average reform city at 71% coverage | Wisconsin coverage = lots the old law upzoned | How sure tornado, earlier methods |
| Former little: station-area lot model | same `in_reform_area` flag | How sure tornado, earlier methods |
| Earlier central: lot-model drift rule | law-on lots in Milwaukee and Madison | How sure tornado, earlier methods |
| Scale check of per-acre rates (14,212 to 151,973) | per-acre method A | MODEL_AND_ASSUMPTIONS_TOD section 4, item 4 |
| `eligible_acres` per place | eligible flag | In the bundle; not drawn on any screen |
| `tod_station_areas.csv` capacity columns, `tod_station_area_summary.csv`, `tod_madison_test_land.csv`, `tod_model_per_acre_*.csv`, `tod_model_params.csv` (Madison overlay FAR), `tod_model_feasibility.csv` | capacity and eligibility | Reference files |

- Not from the tables, so unaffected: the option D former lower (824; its district flag is drawn at random), the band law limits (65 ft, FAR 3.0, 100 homes per acre: constants in `capacity.py`), the record-year scale check of the counted lines.

**The plan for the tables**

- They feed no counted number, so the plan removes their uses and the outputs above.
- **This rerun:** the driver never opens either file. An audit hook stops the run if anything opens them.
- **The tool:** the outputs in the table above would disappear. This thread does not touch `ui/` or the bundles; the change is for review.
- No scripted replacement is needed for counted numbers. If the owner wants any of these what-ifs back, the choices are:
  - district names and allowed density by script from the zoning map layers' own attribute fields;
  - a parse of the fetched code text;
  - dropping that input (the default here).
  - These change the method, so the owner picks.

## 3. What will be rerun

All on set 1 (the 11 original slots), counted path (R1 to R4, New York and Philadelphia rule rows only, Austin from the city land-use swap), with Chicago's R1 list off.

| Item | Method (unchanged from the 2026-12-11 run) |
|---|---|
| Set 1 central | mean of the 11 slots' effects within ¼ mile |
| Fake-stops 90% range | shared city draw, 10,000 sets, seed 20261207; real minus fake 95th to 5th percentile |
| Detectable size and rank | `detect_rank` on the same draws |
| Leave-one-out | Seattle (Mount Baker + Othello) as one unit |
| Hold Out Prediction | exactly as locked in [METHOD_DETAILS_2026-12-14.md](METHOD_DETAILS_2026-12-14.md) section 5: 10 places (Seattle one place); predict each by the mean of the others; misses; RMS miss; count inside each place's own fake-stops 90% range. The locked t-interval and min–max counts are given too. |

- Set 1 only. Post hoc material (set 3, Roosevelt, San Francisco) is not rerun and stays out of the tool.
- **Driver:** `scripts/run_tod_scripted_only_2026_12_14.py`. It imports `run_tod_study_set_2026_12_11.py` functions unchanged.
- **Outputs:** new files `reference/tod_run_2026-12-14_scripted_*.csv`. The 2026-12-11 outputs are not overwritten. Nothing under `data/` is written.
- **Sanity check first:** with Chicago's list on, the driver must reproduce 34.2136 per 100 lot acres a year (10,230 homes). If not, stop.
- **Compared with:** central 10,230 (range 3,830 to 16,745); hold-out RMS miss 12,698, 7 of 10 inside their own fake range.

## 4. Units

- **Effect:** extra homes per 100 lot acres a year within ¼ mile (reform stops minus comparison stops, after minus before).
- **Tool unit:** extra homes near stops, Wisconsin, Years 1–5 = effect × 299.00.

## Results (run 2026-12-14, after the lock in commit 75acdaec)

**Nothing changed.** Every figure equals the 2026-12-11 counted run.

- Sanity check passed: with Chicago's list on, 34.2136 per 100 lot acres a year (10,230 homes).
- The audit hook never fired: neither zoning rule table was opened.
- Tool factor from rule-free land: 299.01 (299.00 with the scale rounded to 1.2269, as used).

**Headline, set 1 (11 slots)**

| Figure | Unit | 2026-12-11 | Scripted only | Change |
|---|---|---:|---:|---:|
| Central | homes, WI, Years 1–5 | 10,230 | 10,230 | 0 |
| Central | per 100 lot acres a year | 34.21 | 34.21 | 0 |
| Fake-stops 90% range | homes, WI, Years 1–5 | 3,830 to 16,745 | 3,830 to 16,745 | 0 |
| Smallest detectable | homes, WI, Years 1–5 | 9,832 | 9,832 | 0 |
| Fake sets at or above real | count of 10,000 | 35 | 35 | 0 |
| Rank of real result | from top, of 10,001 | 36 | 36 | 0 |
| Leave-one-out (Seattle one unit) | homes, WI, Years 1–5 | 7,545 to 12,232 | 7,545 to 12,232 | 0 |

**Hold Out Prediction, set 1 (10 places, Seattle one place; post hoc check, not in the tool)**

| Figure | Unit | 2026-12-11 | Scripted only |
|---|---|---:|---:|
| RMS miss | homes, WI, Years 1–5 | 12,698 | 12,698 |
| RMS miss | per 100 lot acres a year | 42.47 | 42.47 |
| Inside own fake-stops 90% range | places, of 10 | 7 | 7 |
| Inside 90% t-interval | places, of 10 | 8 | 8 |
| Inside the others' min–max | places, of 10 | 8 | 8 |

- Outside their own fake range, as before: Chicago, Portland, Saint Paul.

**Why Chicago did not move**

- 286 Chicago lots within ¼ mile carry a listed Cook class (269 reform, 17 comparison).
- R1 acts only in a lot-window with 100+ raw new homes. None of these lots has one.
- So the Cook list zeroed no homes in the 2026-12-11 run either. Removing it changes nothing.

**Files**

- `reference/tod_run_2026-12-14_scripted_headline.csv`
- `reference/tod_run_2026-12-14_scripted_leave_one_out.csv`
- `reference/tod_run_2026-12-14_scripted_place_effects.csv` (with the 2026-12-11 effects beside, and each place's fake percentiles)
- `reference/tod_run_2026-12-14_scripted_holdout.csv` and `_holdout_summary.json`
- Driver: `scripts/run_tod_scripted_only_2026_12_14.py`

**Left for the owner**

- The tool outputs in section 2 that rest on the zoning tables (old-law placement, per-acre paragraph, Madison test card and share, three earlier-method tornado rows). Remove them, or pick a scripted replacement.
- MODEL_AND_ASSUMPTIONS_TOD section 3 text (coded zoning, 0.719) would need the same change.
