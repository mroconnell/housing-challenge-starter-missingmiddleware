# TOD method details (2026-12-14)

- **Status:** research only. No counted number, tool file or bundle changes.
- **Counted run:** [STUDY_SET_RUN_2026-12-11.md](STUDY_SET_RUN_2026-12-11.md).
- **Units:**
  - "per 100 ac" = extra homes permitted per 100 lot acres a year, ¼-mile band.
  - "WI homes" = extra homes near stops, Wisconsin, Years 1–5 = per 100 ac × 299.00.
- **This version locks two methods before computing** (written 2026-12-14 18:10 UTC):
  - the item 5 prediction check;
  - the item 7 small-record sensitivity.
- Results follow in a later commit.

## Item 5: prediction check, method (locked before computing)

**Label:** "Post hoc check, not in the tool." It sits beside the fake-stops range. It is not a new range.

**Place effects.**
- Read from `reference/tod_run_2026-12-11_place_effects.csv`.
- Set 1 has 10 places. Seattle is one place: the mean of Mount Baker (75.59) and Othello (21.54).
- The post hoc set has 11 places:
  - Seattle is one place: Mount Baker, Othello and Roosevelt (191.88).
  - San Francisco is one place: Balboa Park and Glen Park (4.29).

**Steps, for each set:**
1. **Hold out** each place in turn.
2. **Predict** the held-out place: the plain mean of the other places' effects.
3. **Miss** = actual − predicted. Give it per 100 ac and in WI homes (× 299.00).
4. **RMS miss** = the square root of the mean squared miss over all held-out places.
5. **90% prediction interval** from the other n − 1 places only:
   - predicted ± t(0.95, df = n − 2) × s × √(1 + 1/(n − 1));
   - s is the standard deviation of the other places' effects.
   - Count how many held-out places fall inside. Expect about 9 of 10.
6. **Distribution-free version:** is the held-out place between the others' minimum and maximum?
   - For exchangeable places, the chance is (n − 2)/n: 80% for set 1 (n = 10), 82% for the post hoc set (n = 11).
7. **Report both sets:** set 1, and the set with the post hoc places.

**Rules:**
- No weights, trimming or transforms.
- No tuning: the t multiplier and the formula are fixed above.

## Item 7: big-lot rules at every size, method (locked before computing)

**Code:** `scratchpad/m7/small_records.py`. It is a scratch script and changes no tool file.

**Approach:**
- The script copies `big_lot_check.check` and changes 2 lines:
  - **R1:** drop the `& E._scope.values` term, so a listed use code zeroes the lot's homes in any lot-window, at any size.
  - **R4:** use `S = E[m]` in place of `E[m & E._scope.values]`, so the cap tests every lot-window. The 2+ permit-record and vintage conditions stay.
- R2 and R3 are unchanged: 100+ lot-windows only. R3 also keeps its 20+ units per permit.
- New York and Philadelphia are unchanged. R1–R4 never run there; their rule rows apply.

**(a) Counts:**
- Per set 1 case, take the lot-windows under 100 raw homes that R1 or R4 would change at every size.
- Group them by raw homes in the lot-window: 1, 2–4, 5–19, 20–99.
- Give lot-windows and homes recorded, and homes removed.
- Show the ¼-mile band, by reform and comparison, and all bands.

**(b) Central:**
- Set 1 through the counted path: `load_cases(case_sources(AUSTIN_SWAP))`, then `real_by_place` and the mean × 299.00.
- Report it beside 10,230, after checking that the unpatched run reproduces 34.2136 per 100 ac (10,230).
- Label: "Sensitivity only, not the counted path."
- No fake draws.

**(c) Reasons:** quote the plan's stated reason for each threshold.

## Item 5 addition (owner): range from each place's own fake stops (locked before computing)

Written 2026-12-14 at about 18:40 UTC, as a second locked commit. The first method commit was 0d80c42e.

**The range, for each held-out place p:**
- Centre it on p's prediction: the mean of the other places, as above.
- **90% range** = prediction + p's own fake 5th percentile to prediction + p's own fake 95th percentile.
  - The fakes come from the shared-draw main job, 10,000 sets, seed 20261207.
  - The fake effect stands for the noise a real place would show with no reform effect.
  - So a place's actual effect = its true effect + noise like its fakes.
- **Inside:** low ≤ actual ≤ high. Report the count inside, for example "8 of 10".

**Where each place's fake percentiles come from:**
- **Set 1:** `reference/tod_run_2026-12-11_fake_stops_by_place.csv`, job `set1_shared_main`.
- **Seattle as one place (set 1):** the per-set mean of the Mount Baker and Othello fakes from `run_2026-12-11/work/set1_shared_main.pkl`, read only, then its 5th and 95th percentiles.
  - If the pickle holds no per-set place values, take the Mount Baker and Othello percentiles averaged instead, and say so.
- **Post hoc set:** job `set3_shared_main`. Seattle (3 cases) and San Francisco (2) are already one place each there.

**Units and labels:**
- Give misses, ranges and RMS per 100 ac and in WI homes (× 299.00).
- Label it "Post hoc check, not in the tool".

**Tool-shape JSON:** `reference/tod_holdout_check_2026-12-14.json`, one object per version, in WI homes:
`{id:"holdout", title:"Hold Out Prediction", rms_miss, unit, inside:{count,total}, rows:[{place, actual, predicted, low, high, miss, inside}]}`.

The t-interval and min-max checks above stay as given.
