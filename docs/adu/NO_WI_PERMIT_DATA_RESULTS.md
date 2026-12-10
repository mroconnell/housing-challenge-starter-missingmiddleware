# ADU without Wisconsin local permit data: results

Run 2026-12-10 18:35 UTC under [NO_WI_PERMIT_DATA_PLAN.md](NO_WI_PERMIT_DATA_PLAN.md). The audit cleared the plan and the code (`audit/adu_no_wi_permit_plan_review_2026-12-10.md`; the code fixes went in before the run). Code: [`scripts/run_adu_no_wi_permits.py`](../../scripts/run_adu_no_wi_permits.py). Outputs: `reference/adu_no_wi_permits_{summary,places,top_moves}.csv`. This is a model comparison: Ryan picks. Nothing in the tool has changed.

Units throughout: ADU permits in Wisconsin over Years 1–5 (2027–2031). The 90% range is typical × the A3 factors (0.768 and 1.302).

## Answer

| Version | What it counts | Typical | 90% range |
| --- | --- | ---: | --- |
| Adopted | Extra ADUs: the law's ADUs minus current law (current-law baseline 786) | 10,492 | 8,055 to 13,666 |
| Version N | All ADUs the law produces; no Wisconsin permit data | 11,263 | 8,647 to 14,670 |
| Version N minus 786 | Version N, less today's 786 (a sensitivity that uses Wisconsin permit data) | 10,477 | about 7,861 to 13,884 (ends shifted by 786) |

- **Dropping today's rates (x = 0) explains the whole change: +771.** The ramp, recomputed with x̄ = 0, is a little faster: 0.699 and 0.854 in Years 1–2, against 0.685 and 0.847.
- **Dropping the Madison floor changes nothing (−0.001).** Every area's statewide level is already above 0.2345, so the floor never binds. The order of the two steps doesn't matter: +770.8 and −0.0 either way.
- **No place with its own records builds more today than its version N rate,** so the fixed listing rule lists none:

| Place | Rate today (years) | Permits a year today | Version N rate (with law) |
| --- | --- | ---: | ---: |
| Madison | 0.188 (2022–2025) | 10.0 | 1.82 |
| Milwaukee | 0.086 (2022–2025) | 8.75 | 0.88 |
| Pleasant Prairie | 0.039 (2014–2025) | 0.25 | 1.76 |
| Sun Prairie | 0.051 (group rate after its 2026 reform) | 0.42 | 1.79 |

  Rates are ADU permits per 1,000 single-family homes a year.
- **The biggest movers** are the places that build most today: Madison (+70), Milwaukee (+61), Appleton (+24) and Wauwatosa (+17).

## The two framings (Ryan's choice; the screen must say which it shows)

1. **All ADUs the law produces (version N): 8,647 to 14,670.**
   - No Wisconsin permit data is used, and the 37 hand-coded Wisconsin rules leave the main numbers.
   - The ADUs Wisconsin builds anyway (786) are left out of the subtraction, partly because some of them are already in the all-housing baseline. From California's records, roughly 40% of ADUs appear in the Census permit count. That share is an assumption for Wisconsin.
   - If version N is added to the 125,081 all-housing baseline, roughly 300 ADUs would be counted twice.
2. **Extra ADUs (version N minus 786): about 7,861 to 13,884, or the adopted 8,055 to 13,666.**
   - This matches how TOD and middle housing report (extra homes).
   - It needs the 786, which comes from Wisconsin permit data. Those fetches are scripted and meet the data rules.

The two framings differ by 786, about 7% of the typical figure. The adopted model and "version N minus 786" agree to within 15 permits.
