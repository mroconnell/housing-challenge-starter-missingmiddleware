# ADU: what happens when a scripted source fails (plan; no code yet)

Written 2026-12-10 at Ryan's request in the TOD thread, relayed by the coordinator: when a source page changes, leave that source out of the model and raise a flag. This follows from [MANUAL_DATA_INVENTORY.md](MANUAL_DATA_INVENTORY.md): once the hand-typed counts are replaced by scripts, every ADU input is fetched at build time and can break. **No tool change without Ryan's OK.** The audit reviews this plan and the code.

## The rule

1. **Every fetch is checked before use.** The check covers:
   - HTTP success;
   - the expected file type and columns or table headings;
   - every expected year present;
   - each year's value within a stated tolerance of the last accepted value, so a silent page change can't slip in a wrong number.
2. **A source that fails is left out of that build.** The build doesn't stop and doesn't fall back to an old cached copy. Rehosted files (Massachusetts, Rhode Island) count as failed only if both the official URL and our hosted copy fail.
3. **A flag goes into the bundle.** It records the source, what failed, the date, and the run's result with and without that source. The ADU screen and How sure page show a plain notice, for example: "Oregon's ADU counts could not be read on 2027-02-01, so Oregon is left out of this run. Range with Oregon: 8,055 to 13,666."
4. **One exception: California.** California's place-level counts are the only data that teach the model how places differ (stage 1). Without them the model can't be fitted. If HCD fails, the build stops, keeps the last published bundle, and raises the flag. This needs Ryan's OK, because it departs from "omit and flag".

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
- **Two or more lost:** see [DATA_RULES_CHECK.md](DATA_RULES_CHECK.md) section 3. With only CA, WA and OR left, the range is too wide to use (1,603 to 66,797). The plan proposes a floor: with fewer than 5 test states, the build stops like the California case.

## Wisconsin city sources (13 places: Madison, Milwaukee, Pleasant Prairie, Sun Prairie, Fitchburg, Howard, De Pere, Verona, Waunakee, Kaukauna, Watertown, Neenah, Green Bay)

These set only the current-law baseline (786), not the law's level.

- **If one fails,** the place takes its coded rule group's rate, and the group rate is recomputed from the members left.
- **If a whole group loses every measured member, it falls back to the restricted group's rate.** The build checks the pool membership and flags it. Madison is the main member of the "at benchmark" pool, and Pleasant Prairie and Sun Prairie are in the prohibited pool.
- **Bound:** losing every Wisconsin city source can move typical adoption by at most +771 (10,492 → 11,263), the result with no current-law subtraction ([NO_WI_PERMIT_DATA_RESULTS.md](NO_WI_PERMIT_DATA_RESULTS.md)). One city alone moves it by much less. The code run reports each case.
- **If Ryan picks "all ADUs" (version N), these sources leave the model,** and this section only governs the sensitivity line.

## Five cities in the pooled model (Seattle, Portland, Austin, Denver, Minneapolis)

- **If one fails,** that city's rows leave the pooled fit and the build is flagged.
- **The effect of each drop is not computed yet.** The code run reports it, in the same table form.

## Open for Ryan and the audit

1. The California exception (stop, keep the last bundle, flag) instead of omitting.
2. The 5-test-state floor.
3. Tolerances for the "value changed" check. Proposed: any change to a year already accepted is flagged for review, not silently taken. New years are accepted.
