# Middle housing tool sensitivities: snapshot, 16 December 2026

This file records the middle housing How sure page and its Summary "How we count" line as the live tool showed them on 16 December 2026, before the How sure polish. The tool on `main` at commit `0ca88289` (run `middle-71c6faa8df`) is the version recorded here. To restore it, check out `ui/public/scenarios/middle/runs/middle-71c6faa8df/`, `ui/src/scenarios/middle/index.ts` and `ui/src/howwecount.ts` from that commit.

All results are extra homes in 2–4 unit buildings in Wisconsin over Years 1–5. The main result is 1,570 (projected range −482 to 4,515). Same effect every year: −637 to 5,962.

## Summary "How we count" line (`ui/src/howwecount.ts`, `middle`)

> Homes in 2–4 unit buildings. We measured how these homes changed in the 4 states with statewide middle housing laws, each against similar places in its own region, and did the same for 10,000 groups of 4 states without a law. The reform states beat 85 of every 100 groups, short of the 95 needed to call it clear. So Wisconsin's range still includes zero: the evidence can't tell yet whether the law changes the number of these homes.

## How sure page: what-if rows (`howsure.json` bars, sorted into charts by `middleWhatIfs` in `ui/src/scenarios/middle/index.ts`)

Labels are the bundle's text. The page shows "2027 share" as "Year 1 share" through the year wording in `ui/src/years.ts`. The row "Timing" is the page's own label for `flat_timing`.

| Bundle id | Label (bundle) | Value(s) | Chart | Note (bundle, plus code flag) |
|---|---|---|---|---|
| `flat_timing` | Same effect every year (timing toggle off) | 2,073 | What moves the projected range (inputs) |  |
| `townhouses` | Add townhouses and split-lot homes (×1.5–3) | 3,854 | Other ways to estimate it | Counts more kinds of homes than the range does. |
| `five_six` | Add 5–6 unit buildings (7–27% share) | 1,892 | Other ways to estimate it | Counts 5–6 unit buildings, which the range leaves out. |
| `stronger` | Stronger reform, share 7.2%–26.6% | 1,692 to 2,139 | Other ways to estimate it | A stronger law than the one measured; counts 5–6 unit buildings. |
| `m2_ratio` | Core converted by ratio instead of rate | 2,790 | Other ways to estimate it | +32.7% (−21.4% to +91.9%) on 8,546 baseline 2–4 unit homes (audit, 2026-11-10). |
| `match_nationally` | Match unmatched places nationally (comparison group) | 1,560 | What moves the projected range (inputs) |  |
| `oregon_before` | Oregon's before years 2015–2018 instead of 2015–2019 | 1,454 | What moves the projected range (inputs) |  |
| `census_filled` | Census filled-in permit counts instead of reported only | −382 | What moves the projected range (inputs) | This version failed the fake-years check (it showed a rise before any law), so it is read as partly a trend. |
| `leave_one_state` | Leave one law state out (Oregon out to California out) | 788 to 1,984 | What moves the projected range (inputs) |  |
| `first_year_share` | 2027 share: Oregon's alone (-35%) to none (0%) | 1,515 to 1,658 | What moves the projected range (inputs) |  |

## Side lines (`statewide.json` `side_lines`)

| Id | Shown on | Label | Value | Own range |
|---|---|---|---|---|
| `four_state` | Summary chart and Details | Four-state measured result | 1,570 |  |
| `1_4` | Summary chart and Details | All 1–4 unit buildings | 3,867 | −9,654 to 15,799 |
| `1_6` | Summary chart and Details | Adding 5 and 6 unit buildings | 4,188 | −9,753 to 16,724 |
| `all` | Summary chart and Details | All building sizes | 7,516 | −12,567 to 28,411 |
| `with_addons` | How sure: Possibilities beyond what was measured | With townhouses, split-lot homes and 5–6 unit buildings | 3,854 |  |
| `stronger` | How sure: Possibilities beyond what was measured | Stronger reform (up to 6 homes per lot) | 1,692 to 2,139 |  |

## Other bundle values the page shows

| Field | Value |
|---|---|
| `extra_lines` stronger reform (×1.2) | −581 / 1,891 / 5,440 (not drawn; the page draws its share band 1,692 to 2,139) |
| `extra_lines` with add−ons | −1,184 / 3,854 / 11,084 |
| `range90.coverage` | Built from fake-law estimates, so it already carries their spread and is not widened (shared rule 5). Most of the range is above zero, but it includes a small fall. |
| `timing.note` | 2027 at the measured first-law-year share (about −21% of full size, from Oregon 2022, California 2022 and Vermont 2023), full size from 2028. Three single years: the sign of the 2027 share is not measured. With a negative share, the lower line's 2027 value sits slightly above zero. |
| `howsure.notes` | Trend-adjusted view (post hoc): projecting each state's pre-law trend forward, the after-law years fall below it. / Weakest point: the West comparison group is thin (85 places reporting every year) and lumpy. |
| check `fake_law` (Fake law test) | We ran the same comparison on 10,000 sets of 4 states that passed no law. The real four states' result sits inside the spread of those fakes, so the evidence can't tell yet whether the law adds homes. |
| check `holdout` (Hold Out Prediction) | We hid each law state in turn and predicted it from the other three, with a 90% range sized by how much single states without a law vary by chance. 4 of 4 states landed inside their range: each state's miss is within the chance noise of one state. This is a weak check, not proof the range is right. One state's chance noise is wide, so landing inside is easy, and with 4 states all 4 land inside about 2 times in 3 even when a range is exactly right. The typical miss is about 1,849 extra homes over Years 1–5 in Wisconsin terms. Oregon gained more than predicted; California, Maine and Vermont gained less. |

## Paper rows for middle housing at the time of this snapshot

The Model and Assumptions Overview's middle housing rows (section 2.4, assumptions; section 6.3, sensitivity notes) are recorded in `docs/paper/MODEL_AND_ASSUMPTIONS_OVERVIEW.md` and `docs/paper/ASSUMPTIONS_DETAIL.md` (PR 66, paper doc revision 2981, 16 December 2026). They are not copied here, so there is one copy of each.

