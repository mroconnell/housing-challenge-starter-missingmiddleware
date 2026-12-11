# Wisconsin permit sources under the contest rules (2026-12-11)

**Owner rulings, 2026-12-11.**
- The contest rules as written are the terms standard for every scenario. They replace the stricter "written grant for every use" test.
- A source the tool fetches live fails only if:
  - its terms or robots.txt bar scripts, or a bot wall blocks it;
  - its terms forbid our use;
  - it is restricted or personal data;
  - we rehost it without permission to redistribute.
- The ADU framing stays "extra ADUs over the current-law baseline".
- Ryan: "make those changes", meaning drop De Pere and Pleasant Prairie, and fetch Green Bay from the city's own site.

The full source-by-source table is in [TERMS_CHECK.md](TERMS_CHECK.md).

## What changed in the tool

**De Pere: dropped.**
- Its terms allow "personal use only" and bar reuse.
- Its adapter is no longer in `ADAPTERS` (`missing_middleware/permits/wi_more_cities.py`). It is not fetched and not in the rate pools.

**Pleasant Prairie: dropped.**
- `robots.txt` on `vlg-pleasantprairie-wi.smartgovcommunity.com` disallows `/Public/ReportsView`. That is the report path its adapter read.
- Code changes:
  - `fetch_permits` now raises an error instead of fetching.
  - The village is out of `scripts/build_comparison_permits.py`, the prohibited pool, the pilot pages, the placebo series and the eligible-basis study.
  - Its sample, its data-source page and `reference/pleasant_prairie_adu_equivalent_by_year.csv` are removed.
- The village keeps a model estimate like every other place, now from the prohibited-group rate.
- It stays outside the hold-out draw (`FIT_PLACE_IDS`), so the committed draw still reproduces.

**Green Bay: fetched from the city.**
- The adapter now downloads `https://www.greenbaywi.gov/ArchiveCenter/ViewFile/Item/<id>` instead of Internet Archive copies.
- All 39 files are byte-identical to the earlier copies (sha256 checked 2026-12-11), so its counts do not change.

**Sun Prairie and Fitchburg: kept.**
- "All rights reserved" alone does not stop a live fetch under the contest rules.
- `robots.txt` on both sites bars only admin paths.

## Effect

Unit: ADU permits (second homes on single-family lots) in Wisconsin over Years 1–5 (2027–2031).

| Figure | Before | After |
| --- | ---: | ---: |
| Current-law baseline | 786 | 793 |
| 90% range of the extra ADUs | 7,882 to 14,721 | 7,877 to 14,712 |
| Central (typical adoption) | 10,772 | 10,765 |
| Like OR & RI (lower line) | 6,337 | 6,330 |
| Prohibited-group rate (permits ÷ thousand home-years) | 5 ÷ 214.3 = 0.0233 | 2 ÷ 131.8 = 0.0152 |
| Restricted-group rate (permits ÷ thousand home-years) | 36 ÷ 699.4 = 0.0515 | 36 ÷ 679.8 = 0.0530 |
| Unknown-rules codings, central extra ADUs | 9,593 to 11,015 | 9,599 to 11,092 |

**Each drop alone** (full reruns of the baseline, the CA regression inputs, the pooled fit and the model, 2026-12-11; current-law baseline, permits over Years 1–5):

| Run | Baseline | Change from 786 | Central extra ADUs |
| --- | ---: | ---: | ---: |
| Neither dropped (reproduces the old run) | 785.9 | 0 | 10,771.6 |
| De Pere only | 803.2 | +17.2 | 10,754.6 |
| Pleasant Prairie only | 775.4 | −10.6 | 10,781.8 |
| Both (adopted) | 792.6 | +6.7 | 10,764.9 |

- **De Pere raises the baseline.** It sat in the restricted pool for 36 of 48 months with no permits. Without it the restricted rate rises (0.0515 → 0.0530), and that rate also applies to every place with uncoded rules.
- **Pleasant Prairie lowers it.** Its 3 permits made it the most active prohibited place. Without it the prohibited rate falls (0.0233 → 0.0152), and the village itself moves from its own rate (0.039) to that group rate.

**Why the baseline rises while the prohibited rate falls.**
- The baseline is about 72% assumed rates in uncoded places, which are treated like restricted places.
- The restricted rate rose, because De Pere's 36 months of zero permits left that pool.

**Why the extra ADUs barely move.** The law side does not use these cities.

**Follow-up after the audit (2026-12-11).**
- `scripts/run_ca_regression.py` writes `reference/wi_y_by_area.csv`, which `run_pooled_revision.py` reads, so it must run after `build_wi_baseline.py`. The first push skipped it. Rerunning the whole chain in order left every adopted model output byte-identical. It did update the CA-regression side tables, `ca_regression_wi_activity_groups.csv` among them, which no longer lists Pleasant Prairie.
- `reference/gate5_pilot_multiplier_check.csv` now uses the two remaining pilots (Madison, Sun Prairie).
- `reference/adu_no_wi_permits_*.csv` were regenerated. Three side scripts were also fixed: they looked up the A3 row by the old "t 6 df" label, which broke when Vermont left.
- The bundle check "adopted unknown-rules variant equals the adopted run" now compares unrounded values, with a tolerance of 0.001 permits; the largest gap is 0.00003. The first push had widened the tolerance on the 2-decimal bundle values to 0.0101, because double rounding gave exactly 0.0100 (6330.625 → 6330.62 against 6330.625018 → 6330.63).

**One tool change made along the way.**
- The site bundle's range caveat ("…% of the addition…; the codings tested move the result from … to …") is now read from the outputs (`gate5_trace.csv`, `adu_model_unknown_rules_statewide.csv`), not typed in.
- The share now reads 72%. The typed 74% could not be traced to any file.

## Not changed

- Maine and Utah rehosted copies (`reference/rehosted/`). Rehosting needs permission to redistribute, and the proposed fallback (Internet Archive first, then saved counts) is waiting on Ryan.
- Historical plan and results pages keep their old numbers as a record.
