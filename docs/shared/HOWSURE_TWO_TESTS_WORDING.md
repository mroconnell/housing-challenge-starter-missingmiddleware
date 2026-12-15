# How sure: two tests side by side (proposed wording, for Ryan's OK)

Requested by Ryan, 2026-12-14: show the **Hold Out Prediction** and the **fake places** test side by side on every
reform's How sure page. Post hoc material stays out of the tool. This page lists every label and sentence on screen.

- **Where on the page:** a card right after the two what-if charts, before the other cards. The what-if charts stay
  first, as before. Moving the card to the top is a one-line change.
- **Where the numbers come from:** each bundle's `checks` list. The screen does no sums. One exception: it shows each
  miss as actual minus predicted (see "Open points").
- **Shared code:** `ui/src/checks.ts`. Tests: `ui/tests/howsure_two_tests.spec.ts`.

## Shared labels (all reforms)

| Place on screen | Wording |
| --- | --- |
| Card heading | Two tests of the model |
| Card intro | Two ways to test the model against real places. Each hides something the model knows and checks whether it still gets it right. |
| Left panel, small label | Test 1 of 2 |
| Left panel, heading | Hold Out Prediction |
| Left panel, what it checks | What it checks: we hide one place that had the law, predict its result from the others, and compare. A pass means the misses are small next to the projected range. |
| Right panel, small label | Test 2 of 2: fake places |
| Right panel, heading | The bundle's title (ADUs: "Fake place test"; middle housing: "Fake law test"; TOD: "Fake stops") |
| Right panel, what it checks | What it checks: we run the same comparison on places that got no reform, as if they had. A pass means the real result stands out from the fakes, so it is unlikely to be chance. |
| Typical-miss line | Typical miss (root mean square): **N** [unit][, in Wisconsin terms] |
| Inside line | **N of M** real places land inside their 90% range |
| Range line (fake test; ADU hold-out) | **low to high** [unit] (projected range from this test) |
| Flag when a test cannot run | Not possible |
| Flag when numbers are placeholders | Numbers pending |
| Under a panel with a table | Each place's result is in the table below. |
| Table caption | [Test title], each place held out: [unit][, in Wisconsin terms] |
| Table columns | Held out · Actual · Predicted from the others · 90% range around the prediction · Actual inside? · Miss (actual minus predicted) |

The table sits full width under both panels. Side by side, its six columns did not fit.

## ADUs

Source: `ui/public/runs/<run>/howsure.json` (main 5cafe330; its wording was already approved and is used as is).

| Item | Value |
| --- | --- |
| Hold-out text | We hid each of the 6 statewide-law states in turn and predicted it from the others. The typical miss is about 15%, or about 1,526 extra ADU permits over Years 1–5 in Wisconsin terms. The model predicted too many in Washington, Oregon and Massachusetts, and too few in Rhode Island, Maine and Utah. 6 of 6 landed inside ranges built from the other states. This test sets the projected range. |
| Projected range from this test | 8,261 to 20,698 extra ADU permits, Years 1–5 (from `state.json` range90, because ADU's range is built from this test) |
| Typical miss | 1,526 extra ADU permits, Years 1–5, in Wisconsin terms |
| Inside | 6 of 6 real places (states) land inside their 90% range |
| Table | 6 rows, one per state. Each is Wisconsin's addition if the model missed it like that state. Washington: actual 8,623, predicted 10,758, range 8,035 to 14,404, inside: yes, miss −2,135. |
| Fake test | Fake place test. Flag: Not possible. Text: Non-reform states have no ADU-specific data sets, so there is no like-for-like comparison. The Census permit survey doesn't count ADUs. We found 18 usable places in 5 states; the rule, set before counting, needed 24. |

## Middle housing

Source: `howsure.json` `checks`, added by PR 40 (`middle-howsure-checks`, not merged yet).

- **After PR 40:**
  - **Fake law test:** PR 40's text. Range −482 to 4,515 extra homes in 2–4 unit buildings, Years 1–5.
  - **Hold Out Prediction:** PR 40's text.
    - Typical miss: 1,849 extra homes in 2–4 unit buildings, Years 1–5, in Wisconsin terms.
    - Four rows: Oregon, California, Maine, Vermont (`reference/middle_holdout_check.csv`).
    - The "N of M inside" line and range columns appear once PR 40 adds `inside`, `low` and `high`.
- **Until PR 40 merges (the bundle on main has no `checks`):**
  - **Fake test:** heading "Fake laws". Text: We ran the same comparison on sets of states that passed no law. The projected range is built from the spread of those fakes. Range −482 to 4,515 (the bundle's range90).
  - **Hold Out Prediction:** flag "Numbers pending". Text: Not in this bundle yet.

## TOD

Source: TOD `howsure.json` `checks`. They are built by `scripts/build_tod_bundle.py` from `reference/tod_fake_stops.csv` and
`reference/tod_holdout_check_2026-12-14.json`. Only that file's "set1" entry is used. The entry that adds post hoc
places is left out.

| Item | Value |
| --- | --- |
| Hold-out text | We hid each of the 10 study places in turn (Seattle's two rezonings count as one place) and predicted its effect from the average of the others. The typical miss is about 12,698 extra homes near stops over Years 1–5 in Wisconsin terms, and 7 of the 10 places land inside the 90% range around their prediction. Each row shows what Wisconsin would get if it responded like that place; the tool's estimate is the average over all places, so single places miss by far more than the average does. Small sample: 10 places. |
| Typical miss | 12,698 extra homes permitted near major transit stops, Wisconsin, Years 1–5 |
| Inside | 7 of 10 real places land inside their 90% range (outside: Chicago, Portland, Saint Paul) |
| Table rows | New York (23 rezonings), Philadelphia (83 rezonings), Austin, Charlotte, Chicago, Denver, Portland, Salt Lake City, Saint Paul, Seattle (Mount Baker, Othello) |
| Fake test | Fake stops. Text: In each of the 11 study places (Seattle's two rezonings counted separately), we picked stops that got no reform at random and treated them as if rezoned, 10,000 times. Only 35 of the 10,000 fake sets were as big as the real result, so the real result stands out from chance. The projected range is built from the spread of these fakes. |
| Fake range | 3,830 to 16,745 extra homes permitted near major transit stops, Wisconsin, Years 1–5 |

## Parking and fees

- **Parking:** taken off the tool on 2026-11-12. Its How sure page is not reachable, so nothing changed.
- **Fees:** no fees reform in the tool.

## Open points for Ryan

1. **Test names.** The bundles' titles differ: "Fake place test", "Fake law test" and "Fake stops". The screen shows
   each bundle's own title, so ADU's approved wording stays. The small label "Test 2 of 2: fake places" is the same
   on every page. One shared style, such as "Fake places", "Fake laws" and "Fake stops", needs a bundle edit.
2. **Sign of the miss.** ADU's bundle stores the miss as predicted minus actual. Middle housing and TOD store actual
   minus predicted. The screen shows actual minus predicted for all three, so ADU's Washington row reads −2,135.
3. **TOD hold-out file label.** Both entries in `tod_holdout_check_2026-12-14.json` say "post hoc check, not in the
   tool". On instruction, "set1" is shown. Please confirm, or the file's label should change.
4. **Middle housing hold-out.** `docs/middle/HOLDOUT_CHECK.md` calls it post hoc (added after Test 1's results were
   seen). It is shown because you asked for both tests.
5. **Other post hoc material already on TOD's How sure.** The card "A check against Madison's own overlay (not set in
   advance)" and the ADU side lines marked "post hoc" were not touched.
