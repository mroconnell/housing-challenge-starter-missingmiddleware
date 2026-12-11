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

**Why the baseline rises while the prohibited rate falls.**
- The baseline is about 72% assumed rates in uncoded places, which are treated like restricted places.
- The restricted rate rose, because De Pere's 36 months of zero permits left that pool.

**Why the extra ADUs barely move.** The law side does not use these cities.

**One tool change made along the way.**
- The site bundle's range caveat ("…% of the addition…; the codings tested move the result from … to …") is now read from the outputs (`gate5_trace.csv`, `adu_model_unknown_rules_statewide.csv`), not typed in.
- The share now reads 72%. The typed 74% could not be traced to any file.

## Not changed

- Maine and Utah rehosted copies (`reference/rehosted/`). Rehosting needs permission to redistribute, and the proposed fallback (Internet Archive first, then saved counts) is waiting on Ryan.
- Historical plan and results pages keep their old numbers as a record.
