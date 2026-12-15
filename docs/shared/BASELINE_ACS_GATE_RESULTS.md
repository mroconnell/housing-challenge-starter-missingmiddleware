# Results: the ACS gate in the 50-state range test

Counted run, 2026-12-10, under the locked plan (`BASELINE_ACS_GATE_PLAN.md`, 55dce779; Audit thread cleared it with fixes 1–4 written in). No baseline or tool file changed.

**Status: dropped (Ryan, 2026-12-10/11).** The gate changed little, needs a step with no published precedent, and the baseline is kept Census only (version 6).

Code: `scripts/fetch_acs_gate_b25034.py` (ACS data), `scripts/run_baseline_acs_gate.py` (the test). Outputs: `reference/baseline_acs_gate_{checks,summary,flags,unmatched}.csv`.

## Answer

The gate makes almost no difference to the test, and it raises Wisconsin by 548 homes.

| Measure | Without gate | With gate |
| --- | --- | --- |
| Coverage, 50 states other than Wisconsin (250 checks) | 90.0% | 90.4% |
| Median range width (high ÷ low) | 1.722 | 1.722 |
| Wisconsin checks inside the range (of 5) | 5 | 5 |
| Wisconsin 2027–2031 central (homes permitted) | 118,148 | 118,696 |
| Wisconsin 2027–2031 range (round-4 multipliers) | 53,834–208,537 | 54,083–209,503 |

- One check changed: North Dakota, start year 2018, from outside the range to inside.
- The test widths (1.72) are on start years 2016–2020 only, all leave-one-state-out. They do not compare with today's range (0.456–1.765 × central, width 3.87), which covers 1992–2020 without looking ahead.
- **Test bias (audit fix 4).** The outcome is the Census state total, which leaves out the homes the gate adds, so the gated score can only look the same or worse. A worse gated score would not be evidence against the gate; here it is not worse.

## How much the gate adds in the test

Gate addition as a share of the five-year forecast, per state and start year (255 checks):

| Start year | Places flagged, median state | Places flagged, most | Addition, median state | Addition, largest |
| --- | --- | --- | --- | --- |
| 2016 | 0 | 1 | 0.00% | 0.01% |
| 2017 | 0 | 6 | 0.00% | 0.67% |
| 2018 | 1 | 17 | 0.00% | 0.76% |
| 2019 | 2 | 29 | 0.02% | 1.80% |
| 2020 | 4 | 42 | 0.05% | 2.33% (Alaska) |

Mean addition: 0.10% of the forecast. In early start years the ACS group "built 2014 or later" covers only 2–3 years, so few places are flagged.

## Wisconsin 2027–2031: places the gate raises

ACS 2020–2024, built 2020 or later (divisor 5) against Census permits 2019–2023. 13 places flagged, 10 raised. Five-year additions:

| Place | Added homes |
| --- | --- |
| Milwaukee | 278 |
| Wauwatosa | 129 |
| Marshfield | 66 |
| Superior | 28 |
| Bristol town | 16 |
| Neillsville | 12 |
| Whitestown town | 11 |
| Butler village | 4 |
| Maple Bluff village | 3 |
| Park Falls | 0.3 |
| **Total** | **548** |

- Milwaukee is raised here, unlike in the earlier scratch run (1,180). Census as published gives it 404 homes for 2023–2025 (134.7 a year), below its ACS low pace of 190.2 a year (951 ÷ 5). The earlier run used v5's hand-coded gap years.

## Geography pairing (audit fix 1)

Permit places with no ACS match, per start year: 28–30 of about 15,000 (0.2%). Most in 2020: Massachusetts 6 of 343, Wisconsin 6 of 1,035, Texas 3 of 853.

Two fixes to the pairing code, made during the run, before results were read:

- **Census left the place code blank in some years** (Wisconsin before 2022), so one city got two identities (Wauwatosa was counted twice). Each permit place now has one identity across years (state + Census permit id), and its ACS place code is taken from any year that has it.
- **Connecticut changed its counties in 2022** (planning regions). Town codes are unique within a state, so towns are now paired on state + town code. Connecticut's unmatched towns fell from 150 of 173 to 0.

## Limits

- Start years 2016–2020 only: one growth period, no downturn.
- The five-year windows overlap, so the 255 checks are far from independent.
- Small places have wide ACS margins, so their low estimate is often near zero and they are rarely flagged.
- ACS newest years run low, so with the low estimate the gate raises less, not more.
