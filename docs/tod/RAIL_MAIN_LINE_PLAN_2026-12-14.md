# TOD main line on rail, streetcar and commuter rail only: locked rerun plan (2026-12-14)

Status: plan only, locked before building. The build waits for the audit OK. It goes in a new PR stacked on PR 50, and
nothing merges until the owner confirms.

## The owner's pick

Owner, 22:07 UTC: "Let's do A in the scenario and a sensitivity for B if we added those routes with the same uptake as
rail." Settled with the coordinator as follows.

- **A, the main line.** Qualifying stops are rail, streetcar and commuter rail only:
  - The Hop;
  - the Kenosha streetcar;
  - Metra's Kenosha station.

  They come from the NTM location layer (PR 50). The report-only estimate (`docs/tod/RAPID_BUS_STANDARD_PLAN_2026-12-14.md`,
  Results) is 17 stations, 770.2 ¼-mile lot acres, central 1,318, range 493–2,157.
- **B, a labelled sensitivity.** It adds Madison Rapid Route A and MCTS CONNECT 1, but only the stops their own trips
  serve, at the rail rate. Estimate: 82 stations, 5,693.1 acres, about 9,739 (3,646–15,941).

Why bus rapid transit is out of the main line (owner, 21:37): "we should hold bus stops to a very high standard in
order to qualify". No studied place had BRT, and the national BRT rule did not pan out (rapid-bus plan, amendment 2).

## 1. Stops: one flag, set in one place

- `scripts/build_tod_stops.py` adds a column `flag_rail` to `reference/tod_stops.csv`. It is 1 for stops of an
  NTM rail route type (`transit.is_rapid` with a rail route type), the Kenosha streetcar (SC), The Hop, and NTM
  `stop_type` 2 (Metra).
- `flag_a_rapid` is kept unchanged as the old definition, for the "today" screen's history and for B.
- A constant `MAIN_STOP_FLAG = "flag_rail"` in `missing_middleware/tod/transit.py` says which flag qualifies. Every
  reader below takes it from there.
- **The law's "qualifying" definition** becomes: within ¼ mile of a rail, streetcar or commuter rail station. The
  "15-minute bus within ¼ mile" part leaves the main case. `tod_definition_summary.csv` gets a `main` row on
  `flag_rail` (¼ mile). The old rows stay, renamed `main_rapid_bus_2026-12-14`, so the earlier figures can still be
  traced.

## 2. Land scale

- The statewide acres are computed directly: every lot whose point is within 402 m of a qualifying station (75 m
  merge, the same lot method). The central uses that total and no ratio.
  - Central = e × statewide acres ÷ 100 × 5, with e = 34.2136.
- **s:** Madison has no qualifying station, so A (acres in the two coded cities) becomes Milwaukee city's Hop acres
  only. Then s = statewide acres ÷ Milwaukee's Hop acres. That s is reported, but nothing divides by it.
  - `build_tod_statewide_land_scale.py --flag flag_rail --tag rail` writes a new lot table
    (`wi_lots_statewide_quarter_rail.parquet`; none is overwritten) and `reference/tod_statewide_land_scale.csv`. The
    total row gains a column `statewide_acres`.
  - `build_tod_optiond_line.statewide_scale()` and `study_run.land_factor()` read `statewide_acres` directly.
  - The check that A rebuilds to 4,874.093 now applies only to the all-stops variant.
- `study_run.land_ratio()` = statewide acres ÷ (4,874.1 × 1.2269). The run's results scale by it, unchanged in form.

## 3. Model and placement

- **Place shares** are each place's share of the rail acres, from the same table. Expected: Milwaukee city (The Hop),
  Kenosha city (streetcar and Metra), and any neighbour whose lots fall within ¼ mile. Madison, Wauwatosa, Shorewood
  Hills, Sun Prairie, Burke and Blooming Grove get 0.
- **The current-law baseline near stops, and the station-area home stock** (`run_tod_model.py`) switch to the new
  `main` definition (rail ¼ mile). They are recomputed from the blocks, as now.
- **Pilots** (`build_tod_bundle.build_pilots`):
  - Milwaukee becomes "The Hop corridor". Its corridor acres and homes come from the rail lot table and from blocks
    within ¼ mile of Hop stations, instead of the station-area table that could not split the Hop from CONNECT 1.
  - Madison stays as a pilot that states it has no qualifying stop, so it gets no homes in the scenario. It names the
    B sensitivity figure for Route A.
  - Eau Claire is unchanged (no qualifying stop).
- **Corridor tables:** existing homes from blocks near the qualifying stations, by system. The note "existing homes
  from the old table" is dropped.

## 4. Every line

All of these use the rail acres, through the same scripts. None is hand-edited:

| Line or row | Source | How it changes |
|---|---|---|
| Central, range, leave one place out | `study_run.headline()` | × land_ratio |
| Upper (average scaled to 15%) | `build_tod_optiond_line.py` / `build_tod_causal_lines.py` | rail acres |
| Lower (boundary edge) | `build_tod_causal_lines.py` | rail acres; keeps its "(2026-12-07 data)" label; note "(stops: rail and streetcar, 2026-12-14)" |
| What-ifs: 2×2, trend-adjusted 2×2, line-age matched, district 10% and 25% | same scripts | rail acres |
| Option D lower (lot model) | `tod_optiond_wisconsin_lot_place_fix_equal_fill_k5_s1.csv` (all stations) | × rail acres ÷ all-stops acres, labelled "scaled to rail acres; lot model built on all stations" |
| How sure: hold-out rows, rms miss | `build_tod_bundle.py` | × land_ratio |
| How sure: busiest year per 1,000 homes vs. the highest peer year | bundle check | recomputed on the rail placement; the data-driven text says which lines (if any) are above |

## 5. The B sensitivity

- `scripts/report_tod_brt_tiers.py` writes counts only (stations, acres, central, range; no stop list) to
  `reference/tod_sensitivity_brt_at_rail_rate.csv`. It needs the Madison GTFS at build time, read-only (AQ-082).
- `run_tod_model.py` adds it as a sensitivity row, `brt_served_at_rail_rate`, in `tod_model_sensitivities.csv`.
- Where it is shown:
  - the "How sure" sensitivity list (the tornado);
  - one sentence on the compare screen;
  - the Madison pilot.

  It never appears in the scenario lines, the map or the placement.
- Its labels, all shown with it:
  1. "effect measured at rail stations, applied to bus rapid transit";
  2. "post hoc: this rule was chosen after the numbers were seen";
  3. the owner's reason: bus stops are held to a very high standard, and no studied place had bus rapid transit.

  Credit line wherever its Madison count appears: "Data provided under license granted by City of Madison, WI,
  Metro Transit."

## 6. Bundles, tool text and docs

- Rebuild `build_tod_today_density.py`, `run_tod_model.py --cached`, the TOD bundle and the combined bundle.
- **Tool text naming Route A or CONNECT 1** (`ui/src/scenarios/tod/screens.ts`, `scripts/build_tod_bundle.py`
  AGENCY_LINES, pilots and card text, `ui/src/scenarios/tod/map.ts` key):
  - the scenario text says qualifying stops are rail, streetcar and commuter rail;
  - the "today" screen keeps its rail-and-rapid counts, labelled as today's transit, not as the law's stops;
  - the map draws qualifying stations only. Bus rapid transit is shown pale and labelled "not qualifying".
- **Docs:**
  - `docs/tod/MODEL_AND_ASSUMPTIONS_TOD.md`: a dated bullet and a new qualifying definition;
  - `docs/POLICY_SCENARIO_COMPARISON.md`: TOD row, range and central;
  - `docs/MODEL_AND_ASSUMPTIONS.md`: TOD summary;
  - a new AQ entry recording the owner's pick (22:07 UTC) and the B labels.
- **Not rebuilt (research, kept as dated files):** `run_tod_madison_test.py`, `run_tod_new_city_test.py`,
  `run_tod_causal_predict.py`, `build_tod_net_coverage.py`, `build_tod_wi_rapid_ridership.py` and the stop-trait
  builders. They name Route A and CONNECT 1 as data, not as the law's stops.

## 7. Checks before the PR

- The rail central from the tool matches the report-only estimate (1,318 ± 1), and its range matches 493–2,157 ± 1.
  If either differs, the difference is explained before going on.
- B from the tool matches 9,739 ± 1 (3,646–15,941).
- Place shares add to 100%, and Madison's is 0.
- Python tests, the UI type check and build, and Playwright all pass, with test values updated to the new figures
  and the old ones noted in comments.
- No Madison feed copy and no per-stop list is committed.

## Note (2026-12-14, after the plan was locked; correction from the coordinator)

The law is **¼ mile of qualifying stations**. All land, the central, the range, every line, the placement, the
current-law baseline near stops and the station-area home stock use ¼ mile (402 m). ½ mile appears only in the old
stop-definition rows that are kept for the record (`main_rapid_bus_2026-12-14` and the other earlier rows of
`tod_definition_summary.csv`). The "½ mile" in sections 1 and 3 of the locked text was an error and is corrected to
¼ mile above.

## Note 2 (audit, 2026-12-14): definition wording

The qualifying definition reads: within ¼ mile of a rail, streetcar or commuter rail station, **commuter rail counted at
the rail rate** (Metra's Kenosha station gets the effect measured at the studied places' rail stations).
