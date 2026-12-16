# ADU tool sensitivities: snapshot, 16 December 2026

This file records the ADU sensitivities that the live tool's How sure page showed on 16 December 2026, before the assumptions and sensitivities were aligned. The tool on `main` at commit `826b8ff4` (run `adu-24a1041388`) is the version recorded here. To restore it, check out `ui/public/runs/adu-24a1041388/` and `ui/src/screens/howsure.ts` from that commit.

All results are ADU permits in Wisconsin over Years 1–5. The main result is 13,601 (projected range 8,674 to 21,328).

## Sensitivity cases (`uncertainty.json`)

| Case | Group | Lower | Central | Upper |
|---|---|---|---|---|
| Adopted model (the scenarios) | addition | 11,152 | 13,601 | 20,441 |
| Lower scenario at the 10th percentile of the state spread (Gate 3 definition) | addition | 9,050 | 13,601 | 20,441 |
| Madison on the path of similar cities in Washington and Oregon (before AQ-066) | addition | 10,908 | 13,263 | 19,839 |
| Leave California out of the typical level | addition | 11,152 | 12,432 | 15,230 |
| A stricter correction for California's ADUs on apartment properties | addition | 10,795 | 12,928 | 18,144 |
| Do not scale up states' counts for towns that did not report | addition | 10,142 | 11,796 | 19,515 |
| Scale up for non-reporting towns in Maine, Massachusetts, Rhode Island only | addition | 11,185 | 13,197 | 20,431 |
| Count Washington's law years from enactment, not local compliance | addition | 10,365 | 12,414 | 19,790 |
| Comparison-state counts and coding as at Gate 4 | addition | 9,515 | 10,858 | 18,667 |
| Every comparison year read against 2020-2024 homes (not year-matched) | addition | 11,401 | 14,026 | 20,915 |
| Law years coded as before AQ-065 (Vermont by year built, Oregon from 2019, Seattle 2024 as a law year) | addition | 10,991 | 13,965 | 21,655 |
| States and cities: the 5 city series back in the fit (adopted until 2026-12-14) | addition | 7,438 | 11,982 | 22,696 |
| Vacant-lot share removed (state counts reduced by 4.9%; main until 2026-12-15) | addition | 10,647 | 13,076 | 20,138 |
| Maine's reporting share as a homes share (0.62, not 0.73) | addition | 11,152 | 13,931 | 21,353 |
| Let small high-value villages keep their extrapolated rates | local | 11,152 | 13,601 | 20,441 |
| No slow start: full effect from 2027 | addition |  | 16,286 |  |
| Predict Wisconsin from California's cities only | addition |  | 2,760 |  |
| Minus today's ADUs: Wisconsin permit data and coded rules (the tool's main until 2026-12-14) | addition | 10,479 | 12,928 | 19,767 |
| Minus ADUs already in Census permit counts (42% of today's, a chosen assumption) | addition | 10,870 | 13,318 | 20,158 |

## Side lines (`state.json`)

| Line | Value | Low | High |
|---|---|---|---|
| Typical adoption (the former central) | 13,601 |  |  |
| Median path of the 7 statewide-law states | 10,045 |  |  |
| Like OR & RI (lowest statewide adoption) | 11,152 |  |  |
| Like CA (highest statewide adoption) | 20,441 |  |  |
| High end of the spread between the 7 statewide-law states (a 90th-percentile state) | 20,441 |  |  |
| States and cities: 5 cities back in the fit | 11,982 |  |  |
| Minus today's ADUs (uses Wisconsin permit data) | 12,928 |  |  |
| Minus ADUs already in the all-housing baseline (42% assumed) | 13,318 |  |  |
| A model fitted on California cities alone | 2,760 |  |  |
| Range corrected for the model's average miss |  | 7,854 | 17,607 |
| Adjusted for market heat before each state's law | 14,538 |  |  |
| Market heat: hot-cools / cold-warms part only (post hoc) | 13,570 |  |  |
| Market heat, each state weighted equally (post hoc) | 13,893 |  |  |
