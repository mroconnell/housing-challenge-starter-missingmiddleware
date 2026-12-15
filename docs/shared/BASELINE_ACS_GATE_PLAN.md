# Plan: the ACS gate in the 50-state range test

Locked 2026-12-10 after the Audit thread's review (audit/baseline_acs_gate_plan_review_2026-12-10.md: clear with fixes 1–4 below, now written in). Nothing has been run beyond the feasibility checks below. No baseline or tool file changes.

## Question

Ryan wants the range test and Wisconsin to use one method. Can the 50-state range test use the ACS gate, and what does it do to the range?

- **ACS gate:** flag a place when its Census permits are below the ACS low estimate of homes built in the same years.
- **One rule for a flagged place (confirmed by Ryan, 2026-12-10 15:25 UTC):** its yearly pace becomes the ACS low estimate (estimate minus 90% margin) of homes built in the same years ÷ the calendar years that count covers. It only ever raises a place: if its own 3-year average is higher, it keeps that (Milwaukee and Dorchester in Wisconsin now).
- **Not reported places** (no Census row at all): nothing is added. The state total already counts their permits if they were reported in a county row.

## What the data allow (checked)

ACS 5-year place data, table B25034, newest "year built" group by release (from the Census API):

| ACS release (5 years ending) | Newest group | Years covered |
| --- | --- | --- |
| 2009–2011 | Built 2005 or later | 5–7 |
| 2012–2014 | Built 2010 or later | 3–5 |
| 2015–2020 | Built 2014 or later | 2–7 |
| 2021–2024 | Built 2020 or later | 2–5 |

Census place permits on disk: every state, 2012–2025. Older place files are Midwest only.

- **Geography (audit fix 1).** Each Census permit place is paired with its own ACS geography: a place (fips_place not zero) with the ACS place, otherwise (towns in New Jersey, New York, Pennsylvania, New England and elsewhere) with the ACS county subdivision, as in Middle housing Test 8. Permits are summed when several permit rows share one ACS geography. The count of permit places per state with no ACS match is reported.
- **Divisor, defined once (audit fix 2).** Years covered = release end year − newest group's first year + 1. Examples: 2020–2024 release, built 2020 or later = 5; 2015–2019 release, built 2014 or later = 6. The same divisor is used in the test and in Wisconsin. The 4.5-year version is a check only.
- The gate pairs ACS homes built from year Y0 to the release's end year V with place permits from Y0 − 1 to V − 1 (one-year lag, as in Wisconsin now).
- A forecast made at the end of year t may use only the ACS release ending t − 1 (published in December of year t).
- Releases 2012–2014 need permits from 2009, which only the Midwest has. Releases 2021–2024 serve forecasts from 2022 on, which have no five-year outcome yet.
- **So the gated test can cover forecasts made in 2016–2020 only:** 5 start years × 51 states = 255 checks.

## Design

For every state and start year t in 2016–2020:

- **Ungated forecast:** the state's flat 3-year average (t − 2 to t) × 5.
- **Gated forecast:** the same, plus, for each flagged place, (its ACS pace − its own 3-year average) × 5, when positive.
- **Outcome:** the published Census state total for t + 1 to t + 5.
- **Ratio:** outcome ÷ forecast.

**Wisconsin's gated range (audit fix 3)** uses today's method A multipliers (0.455648 and 1.765042, round 4) with only the central changed. The 2016–2020 test ratios below only compare gated with ungated.

Test range (method A): low and high quantiles of the pooled ratios of the other 50 states, calibrated to hold 90% when each state is left out in turn. The gated and ungated ranges use the same 255 checks.

- The current range uses start years 1992–2020 and never looks ahead in time. That is not possible here: there are only five gated start years. Both versions here are leave-one-state-out on the same years, so they compare fairly with each other. Neither compares directly with the current range.

## Outputs (fixed now)

| Output | Ungated | Gated |
| --- | --- | --- |
| Coverage, leave-one-state-out, 50 states other than Wisconsin | % of checks | % of checks |
| Wisconsin checks held (of 5) | count | count |
| Median width (high ÷ low) | ratio | ratio |
| Places flagged, per state and start year | — | count |
| Wisconsin 2027–2031 central and range | 118,148 central | with the gate (central from the rule above) |

No pick rule. The numbers go to Ryan, who decides.

## Known limits (stated before the run)

- **Bias of the test (audit fix 4).** The outcome is the Census state total, which leaves out the homes the gate adds. So the gated score can only look the same or worse. A worse gated score is not evidence against the gate.
- **ACS newest years run low** (late-built homes are surveyed in fewer years), so with the low estimate the gate raises less, not more.

- **Truth is Census.** The outcome is the published state total. If a place under-reports, its true homes are missing from the outcome too, so the test cannot reward a gate that is right.
- **Only 2016–2020 start years.** All five fall in one growth period. No downturn is in the test.
- **Overlap.** The five-year windows overlap, so the 255 checks are far from independent.
- **ACS margins.** Small places have wide ACS margins, so the low estimate is often near zero and rarely flags them.

## Wisconsin with the one rule (already run, scratch only)

Statewide homes permitted 2027–2031, with the not-reported fill unchanged:

| Version | Central | Range |
| --- | --- | --- |
| v5 now (highest of three rates) | 125,081 | 56,993–220,774 |
| One rule: ACS low estimate ÷ 5 years | 119,611 | 54,501–211,119 |
| One rule, ÷ 4.5 years (v5's divisor) | 119,648 | 54,518–211,184 |
| State totals only (no gate) | 118,148 | 53,834–208,537 |

- Milwaukee: 5,945 → 1,180 over five years. Its ACS low estimate (951 homes built 2020 or later) ÷ 5 is 190 a year, below its own Census pace (236 a year), so it keeps its own pace.
- Wauwatosa: 540 → 137. Superior: 293 → 70.

## Steps

1. Ryan confirms the one rule. Done, 2026-12-10 15:25 UTC ("it's always upwards. Just keep it simple").
2. Audit thread checks this plan; fixes are made before the lock.
3. Fetch ACS B25034 place data for releases 2015–2019 (needed for start years 2016–2020) from the Census API.
4. Counted run, once. Results in `BASELINE_ACS_GATE_RESULTS.md`.
