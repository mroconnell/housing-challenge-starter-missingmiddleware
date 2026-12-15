# ADU: what happens when a scripted source fails (plan; no code yet)

Written 2026-12-10 at Ryan's request in the TOD thread, relayed by the coordinator: when a source page changes, leave that source out of the model and raise a flag. This follows from [MANUAL_DATA_INVENTORY.md](MANUAL_DATA_INVENTORY.md): once the hand-typed counts are replaced by scripts, every ADU input is fetched at build time and can break. **No tool change without Ryan's OK.** The audit reviews this plan and the code.

## The rule

1. **Every fetch is checked before use.** The check covers:
   - HTTP success;
   - the expected file type and columns or table headings;
   - every expected year present;
   - each year already accepted unchanged, so a silent page change can't slip in a wrong number.
2. **A source that fails is left out of that build.** The build doesn't stop and doesn't fall back to an old cached copy. Rehosted files (Massachusetts, Rhode Island) count as failed only if both the official URL and our hosted copy fail.
3. **A flag goes into the bundle.** It records the source, what failed, the date, and the run's result with and without that source. The ADU screen and How sure page show a plain notice, for example: "Oregon's ADU counts could not be read on 2027-02-01, so Oregon is left out of this run. Range with Oregon: 8,055 to 13,666."
4. **Revisions are not failures (Ryan's call, before code).** Official series revise past years routinely (Washington OFM does). Proposed: take the revised value, flag it, and show the run's result with the old and new values. The alternative is to omit the source until someone reviews the change.
5. **One exception: California. This is a cached fallback, labelled as one.** California's place-level counts are the only data that teach the model how places differ (stage 1). Without them the model can't be fitted. If HCD fails, the build stops and the screen keeps the last published bundle, with that bundle's build date shown on the screen and the flag. This needs Ryan's OK, because it departs from "omit and flag".

## What a dropped source does to the range

Units: extra ADU permits in Wisconsin over Years 1–5. Same model, refitted without the state. The range is rebuilt from the remaining states' held-out misses, with t at n − 1 degrees of freedom. Script: `scripts/run_adu_drop_states.py` → `reference/adu_drop_states.csv`.

| Source fails | States left | Typical | 90% range | Test states |
| --- | --- | ---: | --- | ---: |
| None (today) | all 8 | 10,492 | 8,055 to 13,666 | 7 |
| Washington (OFM workbook) | 7 | 11,116 | 8,250 to 14,977 | 6 |
| Oregon (DLCD PDFs) | 7 | 12,834 | 8,653 to 19,034 | 6 |
| Utah (DWS PDFs) | 7 | 10,192 | 7,578 to 13,709 | 6 |
| Maine (MOCA PDF, mirror host) | 7 | 10,312 | 7,951 to 13,373 | 6 |
| Vermont (CCRPC layer) | 7 | 10,772 | 7,882 to 14,721 | 6 |
| Rhode Island (official and hosted copy both fail) | 7 | 10,248 | 7,622 to 13,780 | 6 |
| Massachusetts (official and hosted copy both fail) | 7 | 10,695 | 8,019 to 14,263 | 6 |

- **One state lost moves typical adoption by −3% to +22%.** Oregon matters most: without it the slow side line rests on Rhode Island alone.
- **Two or more lost:** see [DATA_RULES_CHECK.md](DATA_RULES_CHECK.md) section 3. With only CA, WA and OR left, the range is too wide to use (1,603 to 66,797). The plan proposes a floor: with fewer than 5 test states, the build stops like the California case. **The 5 is a convention, not a tested threshold.** Reason: with 5 test states, t is 2.13 (4 degrees of freedom); at 4 it is 2.35 and at 3 it is 2.92. The 3-state case above is already useless. Ryan can pick another number.

## Wisconsin city sources (13 places: Madison, Milwaukee, Pleasant Prairie, Sun Prairie, Fitchburg, Howard, De Pere, Verona, Waunakee, Kaukauna, Watertown, Neenah, Green Bay)

These set only the current-law baseline (786), not the law's level.

- **If one fails,** the place takes its coded rule group's rate, and the group rate is recomputed from the members left.
- **If a whole group loses every measured member, it falls back to the restricted group's rate.** The build checks the pool membership and flags it. Madison is the main member of the "at benchmark" pool, and Pleasant Prairie and Sun Prairie are in the prohibited pool.
- **Both directions are possible.**
  - *Up:* a fallback to a lower rate raises the result. Losing every Wisconsin source would raise typical adoption by at most +771 (10,492 → 11,263, the result with no current-law subtraction; [NO_WI_PERMIT_DATA_RESULTS.md](NO_WI_PERMIT_DATA_RESULTS.md)). Example: Madison's 0.188 falling back to the restricted 0.051.
  - *Down:* a fallback to a higher rate lowers the result. Example: a prohibited-pool place at 0.023 falling back to the restricted 0.051. Not computed yet.
  - The code run reports each city and each pool fallback, both directions.
- **If Ryan picks "all ADUs" (version N), these sources leave the model,** and this section only governs the sensitivity line.

## Five cities in the pooled model (Seattle, Portland, Austin, Denver, Minneapolis)

- **If one fails,** that city's rows leave the pooled fit and the build is flagged.
- **The effect of each drop is not computed yet.** The code run reports it, in the same table form.
- **Seattle is the likeliest to break** (its series is parsed from a PDF report). Plan: fit without Seattle and flag it. Switching to Seattle's city permit data instead would change the numbers, so it would need Ryan's OK.

## Green Bay and Kaukauna (sources outside the cities' own sites)

- **Green Bay (Internet Archive copies):** the audit accepts these if each copy's capture date and SHA-256 are recorded. Whether an archive copy counts as an official source is still open (organisers' question Q21, for office hours).
- **Kaukauna (Municode Meetings):**
  - **Robots files allow our fetch.** meetings.municode.com allows all bots, with the signal "search=yes, ai-train=no, use=reference". The kaukauna-wi.municodemeetings.com robots file bars only a list of named AI crawlers and some system folders. Our plain user agent isn't on that list. It asks for a 15-second crawl delay.
  - **The Municode terms page can't be read by script.** It returns a Cloudflare bot check (HTTP 403), which we don't get around. If the terms bar automated access, Kaukauna becomes development only. Someone needs to read the terms in a browser.
  - **The OCR is scripted but runs only on a Mac.** Image rotation uses `sips`, a macOS tool, and the results are cached in `.ocr.json`.
- **Every Wisconsin place has judgment tables in code, written by AI helpers.** Each adapter has a `JUDGMENTS` table: a yes/no on each candidate permit. They are not scripted (see "Judgment tables" below):
  - the 8 places;
  - Madison and Pleasant Prairie (`SECOND_HOME_JUDGMENTS`).

## California 2012–2019 sheet (BuildinganADU.com)

A third party's Google Sheet, with no licence stated and editable by its owner. It supplies California ADU permits by city for 2012–2019 and feeds stage 1, so it is essential.

- **Pin it.** Record the accepted export's SHA-256. A changed export is treated as a revision: take the new values and flag them.
- **If it can't be read, the California rule applies.** The build stops, the screen keeps the last published bundle, and its date is shown.
- **Check (a), done 2026-12-10: the sheet matches HCD's own reports in the overlap years,** except Los Angeles in 2019. The comparison uses places outside the California holdout and HCD APR Table A2 ADU permits (`bp_units_primary`).

  | Year | Places in both | Sheet total | HCD total | Places exactly equal |
  | --- | ---: | ---: | ---: | ---: |
  | 2018 | 268 | 8,049 | 7,967 | 223 |
  | 2019 | 294 | 13,483 | 11,595 | 221 |

  - The correlation across places is 0.999 in 2018 and 0.998 in 2019.
  - Most of the 2019 gap is Los Angeles: 6,747 in the sheet against 4,792 in HCD's report.
  - 278 more place-years in the sheet show 0 ADUs and have no HCD ADU row, which is consistent.
  - **The HCD side is filtered to ADUs.** It is limited to `unit_cat == "ADU"` rows. `bp_units_primary` is the permit-date measure (`ca_inputs.py` line 99), not the ADU filter.
  - **The 2019 gap is not small:** +1,888 permits (+16%), mostly Los Angeles. HCD's own published 2019 statewide ADU total has not been checked yet. Until it is, which source is closer is unknown.
- **Check (b), not run yet: the model using only HCD years (2018 on).** This drops the sheet entirely. Plan, as amended by the audit on 2026-12-10:
  1. **Range.** Rebuild it from the new held-out misses (t at 6 degrees of freedom × the new RMS), as `run_adu_drop_states.py` does. Show the A3-scaled range beside it, and label each.
  2. **What the sheet actually feeds (checked in code 2026-12-10).** It is less than the audit's list.
     - The pooled model's California rows are 2020–2025, all from HCD. The ramp (68.5% and 84.7%) is built from those rows, so the sheet doesn't touch it directly.
     - The sheet enters only through each place's **pre-law rate**, the 2017–2019 average (`WAVE3_PRE`, `ca_regression.py` line 39). HCD covers 2018 and 2019 (`ca_study.py` line 162); the sheet supplies only 2017.
     - The 2014–2016 grouping (`WAVE1_PRE`) is used only in the event-time variant, which is not adopted.
     - **So check (b) is: pre-law rate from 2018–2019 (HCD only) instead of 2017–2019.**
     - The run reports how the change flows through: the pre-law rates, the stage-1 fit, the ramp (it can move through the fit) and the Wisconsin result.
  3. **Each state's held-out miss** is reported, not only the RMS.
  4. Typical figure and range, against today's 10,492 (8,055 to 13,666).

### Check (b) result (run 2026-12-10, `scripts/run_adu_ca_pre_2018.py`; run before code review, then accepted by the audit)

The audit cleared the scope before the run; the code was reviewed after it. Outputs: `reference/adu_ca_pre_2018_{summary,state_misses}.csv`. Units: extra ADU permits in Wisconsin, Years 1–5.

| | Adopted (pre-law 2017–2019) | HCD only (pre-law 2018–2019) |
| --- | ---: | ---: |
| Typical | 10,492 | 10,484 |
| 90% range from the new held-out misses (t 1.943 × RMS) | 8,055 to 13,666 | 8,042 to 13,666 |
| 90% range, A3 factors scaled | 8,055 to 13,666 | 8,049 to 13,655 |
| Held-out RMS (log), 7 test states | 0.1360 | 0.1364 |
| Ramp, Years 1–2 | 68.50%, 84.69% | 68.60%, 84.82% |
| Wave-3 cutoff (pre-law rate per 1,000 homes a year) | 1.038 | 1.324 |
| Median California pre-law rate | 0.337 | 0.435 |
| California places in the fit | 457 | 458 (adds Shafter) |

- **Dropping the sheet changes typical adoption by −8.5 permits (−0.1%).**
- **The extra place is Shafter (Kern County).** The sheet has no row for it in 2017, so the adopted 3-year pre-period is incomplete and Shafter is left out. With 2018–2019 only it is complete: 14 and 16 ADUs, 4,816 homes, rate 3.11, group active.
- **30 of 457 California places change group,** all between neighbouring groups:
  - 7 active → middle;
  - 9 middle → active;
  - 14 middle → restrictive.
- **Each state's held-out miss moves by at most 0.001 (log).** Washington +0.187, Vermont +0.175, Massachusetts +0.143, Oregon +0.120, Rhode Island −0.088, Utah −0.074, Maine −0.130 (HCD-only version).
- The 2-year pre-law rate is noisier: the cutoff rises from 1.038 to 1.324, as 2017 was a low year. That is a known cost of the change, not a reason to reject it.
- **So the sheet can be dropped with almost no effect on the result.** This is Ryan's call.

## Kaukauna OCR

The OCR step rotates images with `sips`, which exists only on a Mac. Two options:
- **(i) Proposed:** switch the rotation to Pillow, which works everywhere. This is a code change and needs Ryan's OK. Pillow isn't a direct dependency yet, so the licence check would run.
- **(ii)** Keep `sips` and document the cached OCR output (`.ocr.json`) with its SHA-256, so other machines reuse it.

## Judgment tables: no street addresses

All 11 Wisconsin adapters were checked on 2026-12-10: no house number appears with a street name. The judgment notes mask house numbers as "xxx", so a note reads like "xxx Fern St". The one match was a made-up docstring example in `pleasant_prairie.py`.

## Judgment tables: not scripted (Ryan's rule, 2026-12-10)

**Who wrote them.** AI helpers (Claude sessions in this project) wrote every `JUDGMENTS` and `SECOND_HOME_JUDGMENTS` table in Gate 2. This was checked in the project's session records. The comments in the adapters say "judged by hand", "hand-reviewed" or "manual review"; that wording is wrong and should be fixed with the change below.

**What they decide.** Each table rules on the candidate permits that the scripted text and parcel rules flag but can't settle. Counts of yes and no rulings, by place:

| Place | Rulings "counts" | Rulings "doesn't count" | Permits used (2022–2025) | Upper (every candidate counted) |
| --- | ---: | ---: | ---: | ---: |
| Madison | 14 | 1 | 40 | 40 |
| Kaukauna | 7 | 11 | 7 | 8 |
| Watertown | 2 | 14 | 2 | 5 |
| Green Bay | 0 | 13 | 0 | 6 |
| De Pere | 0 | 18 | 0 | 5 |
| Verona | 0 | 10 | 0 | 3 |
| Howard | 0 | 21 | 0 | 1 |
| Pleasant Prairie | 0 | 3 | 0 | 1 |
| Neenah | 0 | 6 | 0 | 0 |
| Waunakee | 0 | 2 | 0 | 0 |

The ruling counts come from the adapter files. The two permit columns come from `reference/wi_measured_permits_2022_2025.csv`. Milwaukee, Sun Prairie and Fitchburg use no judgment tables.

**Options:**
1. **Use version N (all ADUs), if Ryan picks it.** No Wisconsin permit data enters the main numbers, so the tables become development only. Nothing else is needed.
2. **Replace the rulings with fixed scripted rules,** and show both ends:
   - *Lower:* count only what the rules settle. Madison loses its 14 ruled permits and Kaukauna and Watertown lose theirs.
   - *Upper:* count every candidate (the "upper" column).

   Both ends are scripted, so the 786 becomes a scripted range. The effect on the headline goes both ways and is not computed yet. The lower end shrinks the 786 and raises typical adoption, by at most +771. The upper end raises the 786 and lowers typical adoption. Both ends will be reported.
3. **Keep the rulings as a dev-only check behind a switch, off by default and labelled as a development check,** and use option 2's scripted ends in the tool.

**Proposed:** decide together with the framing choice. Under "all ADUs" this is option 1. Under "extra ADUs" it is option 2 (the run will compute the change in the 786 and the headline). This is a tool change, so it needs Ryan's OK.

## Open for Ryan and the audit

1. The California exception (stop, keep the last bundle, flag) instead of omitting.
2. The 5-test-state floor.
3. Revisions: take the new value and flag it (proposed), or omit the source until reviewed.
4. Seattle: fit without it if it breaks (proposed), or switch to city permit data.
5. Kaukauna: someone reads the Municode terms in a browser (Ryan).
6. Kaukauna OCR: switch to Pillow (proposed) or keep the documented Mac-only cache.
7. California sheet: drop it (check (b): −8 permits) or keep it.
8. Judgment tables: option 1 if Ryan picks "all ADUs", option 2 if he picks "extra ADUs".
