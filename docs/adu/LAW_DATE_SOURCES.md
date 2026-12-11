# ADU law dates: where each one comes from

Written 2026-12-10 after Ryan's ruling: keep law timing, publish the law tables in the repo, and cite where each date came from, preferably published research. **No number has changed.** Where a source differs from the model, it is listed here for the audit and Ryan.

The model uses the date a law binds (`treatment_date`, or the effective date where no later compliance date applies). Each row says which kind of date it is.

## Published research checked

- **Mercatus, "A Taxonomy of State ADU Laws 2025" (Hamilton and Peterson, August 2025), Table A1.** It lists each state's laws by bill and **year only**, with no month or day. So it can confirm the bill and year, but not the date the model uses.
- **Pew, "Accessory Dwelling Units Can Meaningfully Boost Housing Supply" (October 2026).** Ryan supplied the PDF (in `data/raw/pew_adu_2026/`; Pew's site refuses scripted reads). Its Figure 5 groups states as strong or weak as of July 2026, building on Mercatus. "Strong" means by right where single-family homes are allowed, and no owner-occupancy or parking requirements "in most cases". It gives no law dates.
  - Strong: California, Washington, Oregon, Massachusetts, **Maine**.
  - Weak: Utah, Rhode Island, **Vermont**.
- **Where research gives only a year, the exact date is cited to the session law or statute itself.** These are primary sources and public domain; they are already linked in `missing_middleware/comparison/statewide_states.py` and `other_cities.py`.

## States in the model

| State | Date the model uses (kind) | Primary source (already in code) | Mercatus Table A1 | Agree? |
| --- | --- | --- | --- | --- |
| California | 2017-01-01 and 2020-01-01 (effective) | Chaptered bills 2016 and 2019; HCD ADU page | SB 1069 and AB 2299 (2016); SB 13 (2019) | Yes: the 2016 bills took effect 2017-01-01 and the 2019 package 2020-01-01 |
| Washington | 2023-07-23 (effective); 2025-06-30 local compliance (sensitivity) | Session law, Ch. 334, Laws of 2023 | HB 1337 (2023) | Yes |
| Oregon | 2018-07-01 (effective) | SB 1051 enrolled, 2017 Or. Laws ch. 745 | SB 1051 (2017) | Yes: passed 2017, effective 2018 |
| Rhode Island | 2024-06-25 (effective) | P.L. 2024 ch. 284, 285 | HB 7062 (2024) | Yes |
| Massachusetts | 2025-02-02 (ADU section effective) | Acts 2024 c. 150 | H 4726 (2024), plus 760 CMR 71.00 | Yes: H 4726 is the bill that became c. 150 |
| Maine | 2024-01-01 and 2024-07-01 (local compliance) | LD 2003 (2022); 30-A M.R.S. §4364-B | LD 2003 (2022); LD 1829 (2025) | Yes. LD 1829 comes after the model's data years |
| Utah | 2021-10-01 (ADU sections effective) | HB 82 (2021), Laws of Utah 2021 ch. 102: the enrolled bill enacts §10-9a-530 (Section 4). Section 16 of the enrolled bill: "(1) Except as provided in Subsection (2), this bill takes effect on May 5, 2021. (2) The actions affecting the following sections take effect on October 1, 2021: ... (b) Section 10-9a-530". Read 2026-12-10 from le.utah.gov/~2021/bills/hbillenr/HB0082.htm (SHA-256 ad45976a…de14) | "§ 530: Internal ADUs (2023)" | **Year differs.** §530 was created by HB 82 in 2021 (confirmed from the enrolled bill). Mercatus's "2023" is likely a later version of the section. What changed in 2023 is not confirmed yet: the code site shows no version history to scripts. If it was a real change, the plan is to rerun Utah's held-out miss with that date as a sensitivity |
| Vermont | 2020-10-12 (Act 179, "shall take effect on passage"; signed 2020-10-12) | Act 179 (S.237), Sec. 1, amending 24 V.S.A. §4412(1)(E). Statute history note: "2019, No. 179 (Adj. Sess.), § 1, eff. Oct. 12, 2020" | 24 V.S.A. § 4412 (2024) | **Differs.** See the Vermont note below |

### Vermont: what changed in 2020, in the same terms as other states

Read from the Act 179 text (2020):
- **Before 2020, Vermont already required towns to allow one ADU as a permitted (by-right) use,** within or attached to a single-family home. It carried two limits:
  - the home had to be owner-occupied, on an owner-occupied lot;
  - the ADU had to be "an efficiency or one-bedroom apartment".
- **Act 179 removed both limits.** It also kept the size cap at the greater of 30% of the home's floor area or 900 square feet.
- **Act 47 (2023)** amended §4412 again, effective 2023-07-01; what it changed for ADUs is not read yet.

**Utah, under the same terms.** HB 82 makes internal ADUs "a permitted use". It defines the "primary dwelling" as one "occupied as the primary residence of the owner of record". It also lets a town "prohibit the rental of an internal accessory dwelling unit if the internal accessory dwelling unit is located in a dwelling that is not occupied as the owner's primary residence" (§10-9a-530(4)(j), enrolled bill). So Utah's 2021 law is by right, with owner occupancy allowed: the same kind of law as Vermont's pre-2020 law.

**The model codes the two states under different definitions.** The audit asked for each option to be applied to every state, not just Utah and Vermont (2026-12-10).

#### Every model state, at its coded date

Sources: `statewide_states.py` fields `by_right` and `owner_occupancy_banned` (each cited there), plus the Act 179 and HB 82 readings above.

| State | Coded law and date | Permitted use (by right) at that date | Owner occupancy banned at that date | Earlier permitted-use law |
| --- | --- | --- | --- | --- |
| California | 2019 package, 2020-01-01 (stage-1 law year); the 2016 laws (2017) are treated as "before" | Yes (ministerial) | Yes, from 2020 | Yes: AB 1866 (2002, ministerial review from 2003) |
| Washington | EHB 1337, 2023-07-23 (compliance 2025-06-30) | Yes | Yes | 1993 law (RCW 43.63A.215) required ADU rules; not checked as by right |
| Oregon | Model already codes Oregon from 2020 (AQ-065 law-year rule: 2019 dropped, k = year − 2019; `pooled_revision.recode_oregon`). SB 1051 took effect 2018-07-01 | Partial (reasonable siting and design rules) | Yes from 2020-01-01 (HB 2001) | — |
| Rhode Island | P.L. 2024 ch. 284/285, 2024-06-25 | Partial (limited lot types) | **No** (owner occupancy not required only in two cases) | — |
| Massachusetts | Acts 2024 c. 150, 2025-02-02 | Yes | Yes | — |
| Maine | LD 2003, 2024-07-01 | Partial (conditional use can still apply) | **No** (ban only from LD 1829, 2026–2027) | — |
| Utah | HB 82, 2021-10-01 | Yes, internal ADUs only | **No** (towns may bar renting unless the owner lives there) | — |
| Vermont | Act 179, 2020-10-12 | Yes (since 2004) | Effectively yes: Act 179 removed owner occupancy from the by-right protection. Not an explicit ban; still to be confirmed | Yes: 2004 |

#### What each option does

- **Option 1, "permitted use":**
  - California's event would move to 2003 (AB 1866), before its data. That breaks stage 1, which is built on California's 2017 and 2020 waves.
  - Vermont's event moves to 2004 and it leaves the fit.
  - So **option 1 can't be run without rebuilding the California stage.**
- **Option 2, "permitted use and no owner-occupancy rule":**
  - Rhode Island, Maine and Utah all allowed owner occupancy at their coded dates, so all three leave the fit.
  - Oregon needs no change: the model already codes it from 2020, when HB 2001 banned owner occupancy. My first draft wrongly said its date would move.
  - California (2020), Washington, Massachusetts and Vermont fit.
  - That leaves **4 test states, below the proposed floor of 5.** The Utah-only result (7,578 to 13,709) is therefore not option 2's result, which would be wider.
- **What the project already decided (AQ-034, Ryan, 2026-10-24):** the treatment is "when a jurisdiction reached near-benchmark rules". Read strictly against a benchmark that bans owner occupancy, that is option 2.

#### Option 2 run (2026-12-10; plan cleared by the audit, then run)

Code: `scripts/run_adu_drop_states.py` → `reference/adu_drop_states.csv`. Same model, refitted without the states that leave. The range comes from the remaining test states' held-out misses, with t at n − 1 degrees of freedom. Units: extra ADU permits in Wisconsin, Years 1–5.

| Version | Test states | t | Held-out RMS (log) | Typical | 90% range |
| --- | ---: | ---: | ---: | ---: | --- |
| Today: 8 states, with the definition mismatch disclosed | 7 | 1.943 | 0.136 | 10,492 | 8,055 to 13,666 |
| Option 2, Vermont kept (CA, WA, OR, MA, VT) | 4 | 2.353 | 0.123 | 9,586 | 7,177 to 12,802 |
| Option 2, Vermont out (CA, WA, OR, MA) | 3 | 2.920 | 0.192 | 10,009 | 5,719 to 17,516 |

- **Both option 2 runs are below the proposed floor of 5 test states.** Ryan weighs that.
- **Every test state left under option 2 is over-predicted.** A miss is log(predicted ÷ actual), so positive means the model predicted too many ADUs.

  | Held-out state | Today | Option 2, Vermont kept | Option 2, Vermont out |
  | --- | ---: | ---: | ---: |
  | Washington | +0.187 | +0.185 | +0.254 |
  | Oregon | +0.119 | +0.058 | +0.174 |
  | Massachusetts | +0.143 | +0.082 | +0.124 |
  | Vermont | +0.174 | +0.128 | — |
  | Rhode Island | −0.088 | — | — |
  | Maine | −0.129 | — | — |
  | Utah | −0.073 | — | — |
  | **Mean miss** | **+0.048** | **+0.113** | **+0.184** |
  | RMS miss | 0.136 | 0.123 | 0.192 |

  The states option 2 drops are exactly the ones the model under-predicted. Without them the model over-predicts every test state, by about 12% on average with Vermont kept (a mean log miss of 0.113) and 20% without it. A range centred on the typical figure and built from the RMS hides that one-sided pattern.
- **The narrower option 2 range (Vermont kept) is not more certain.** An RMS from 4 states is very noisy. The range is narrower only because the dropped states missed in the other direction, which cancelled part of the spread.
- **This is a correction made after the fact.** Read strictly, AQ-034's rule ("near-benchmark rules") matches option 2. Today's coding of Utah, Rhode Island and Maine departed from it.
- **What the rerun touches:**
  - The slow ("like Oregon and Rhode Island") side line loses Rhode Island and rests on Oregon alone: 5,466 (Vermont kept) and 5,563 (Vermont out), against 6,320 today.
  - The range factors are rebuilt from the states left.
  - The ramp is refitted from the states left.
  - There is no fake-law count for ADUs.
  - The How sure page would need its state list, range text and side lines updated.
- **Vermont still needs a firm answer:** does Act 179 bar towns from requiring owner occupancy, or only stop protecting it?

**How this fits the other states.** In Mercatus's terms, a "strong" law allows ADUs by right and bans owner-occupancy rules, among other things. Vermont's pre-2020 law was by right but required owner occupancy. So 2020 is the year Vermont removed owner occupancy, not the year it first allowed ADUs, and the model's other states mark the year their law first did both. Whether Vermont fits a 2020 event is Ryan's call. The audit asks for Vermont's held-out miss under the other reading (no 2020 event); not run yet.

## Cities in the model

Mercatus and Pew cover states only. Every city date is cited to the city's own ordinance (primary), already in `other_cities.py`:
- Seattle: Ord. 125854, 2019.
- Portland: Ord. 187471, 2016, and the Residential Infill Project ordinances.
- Austin: Ord. 20151119-080.
- Denver: 2023 and 2024 text amendments.
- Minneapolis: 2014 ordinances and the 2020 and 2021 changes.

**No outside research source has been found for these dates.** Two dates are only partly confirmed:
- Seattle's 2009 effective date is marked "source_lead";
- Minneapolis's 2014 and 2021 effective dates are confirmed for adoption only.

## Wisconsin, 37 places (`reference/wi_adu_rules.csv`)

- **299 rule rows; every one has a source URL**, mostly the municipal code: Municode, ecode360, city Legistar pages, plus 10 Internet Archive copies.
- **By verification status:**
  - 226 verified against the ordinance text;
  - 53 marked "source_lead";
  - 20 "unknown".
- **No published research covers these places.** The ordinances themselves are the citation.
- **These set only the current-law rate groups (the baseline, 793 permits since 2026-12-11; 786 before).** Under "all ADUs" (version N) they would leave the main numbers; the owner kept "extra ADUs" (2026-12-11).
- **The audit's rule:** use the 226 verified rows; the 20 unknown stay unknown and are never guessed; the 53 "source_lead" rows are verified against the ordinance text or treated as unknown.
- **If all 53 became unknown (rough estimate made 2026-12-10 on the 786 baseline, before De Pere and Pleasant Prairie were dropped; not a model run):**
  - 14 places have a source_lead row on a provision that sets their group. Milwaukee and Pleasant Prairie then used their own permit records, so they didn't move (Pleasant Prairie now takes its group rate).
  - Five prohibited-group places (70,291 single-family homes) would move from 0.023 to the unknown-place rate of 0.051. That adds about 10 to the 786.
  - Appleton (18,771 homes) would move from the benchmark rate of 0.188 to 0.051. That removes about 13.
  - Net: the 786 moves by about −3, and typical adoption by about +3.
  - This ignores changes to the group pools themselves; a model run would include them.

## California local ordinances (`reference/ca_ordinances_2019.csv`, 73 places)

These are **not used by the ADU model.** They feed the California rules-versus-activity check and the parking events study, so they are development only. Every row has a source URL, mostly Internet Archive copies of code pages.

## Other strong- and weak-law states (side lines and lists only)

`statewide_states.py` cites session law or statute for each. Mercatus Table A1 lists the same bills for these states:
- Arizona, Arkansas, Colorado, Connecticut, Hawaii, Iowa;
- Maryland, Montana, Nevada and New Hampshire.

Two effective dates there are still "source_lead": Arizona and Arkansas.

## For the audit and Ryan

1. **Utah and Vermont differ from Mercatus** in which law and year they name. Neither changes the model's date, but the How sure page should say why the model's date differs.
2. **Pew is unchecked.** A browser read is needed.
3. **Partly confirmed dates:**
   - Wisconsin: 73 rule rows not verified (53 "source_lead", 20 "unknown");
   - cities: Seattle 2009, Minneapolis 2014 and 2021;
   - states: Arizona and Arkansas effective dates.
4. **Publishing the tables.** All the law tables are already in the repo (`reference/wi_adu_rules.csv`, `reference/ca_ordinances_2019.csv`, `statewide_states.py`, `other_cities.py`), with a source on every row. Next step if Ryan agrees: export the state and city dates to one CSV with the columns above, so the credits and assumptions pages can link to it.

## How strong each state's law is (Ryan, 2026-12-10)

Ryan: keep all 8 states in the model, group them by law strength, and follow the published research for the groups. The groups below follow Pew's 2026 strong/weak rating (Figure 5), which builds on Mercatus 2025. "Benchmark" here means ADUs allowed by right, and towns can't require the owner to live there. The miss is from today's adopted run: log(predicted ÷ actual), so positive means the model predicted too many.

| Group | State | Why | Miss |
| --- | --- | --- | ---: |
| Stronger than benchmark | California | Allows multiple ADUs per lot, allows ADUs with multifamily homes, and funded a state agency to enforce the rules (Ryan's wording) | fitted, not held out |
| Benchmark | Washington | By right, no owner-occupancy rule | +0.187 |
| Benchmark | Oregon | By right, no owner-occupancy rule | +0.119 |
| Benchmark | Massachusetts | By right, no owner-occupancy rule | +0.143 |
| Weaker than benchmark | Rhode Island | Towns can still require the owner to live there | −0.088 |
| Benchmark | Maine | Pew 2026 rates it strong. Its explicit ban on owner-occupancy rules (PL 2025 c. 385, 30-A M.R.S. §4364-B(4)(E)) came after the model's data years, so during those years towns could still require it | −0.129 |
| Weaker than benchmark | Utah | Towns can still require the owner to live there | −0.073 |
| Weaker than benchmark | Vermont | Pew 2026 and Mercatus 2025 rate it weak. The statute (24 V.S.A. §4412(1)(E), read 2026-12-10) makes one ADU a permitted use "subject to the same review, dimensional, or other controls" as a single-family home, with no explicit ban on owner-occupancy or parking rules | +0.174 |

Misses by group: benchmark Washington +0.187, Oregon +0.119, Massachusetts +0.143, Maine −0.129; weaker Rhode Island −0.088, Utah −0.073, Vermont +0.174. There is no clear pattern by group, and with 3–4 states in each it could not be read reliably anyway. Maine and Utah may also leave the model under the terms rule ([TERMS_CHECK.md](TERMS_CHECK.md)).


### Ranking (Ryan's suggested order, 2026-12-10)

| Rank | States | Why, from the research |
| ---: | --- | --- |
| 1 | California | Stronger than benchmark: multiple ADUs per lot, ADUs with multifamily homes, a funded state enforcement agency |
| 2 | Washington, Oregon, Massachusetts | Pew "strong" for the whole period the model learns from |
| 3 | Maine | Pew "strong" as of 2026, but its ban on owner-occupancy rules came only in 2025, after the model's data years |
| 4 | Vermont, Utah, Rhode Island | Pew "weak" (Vermont, Utah and Rhode Island are also weak in Mercatus 2025). Tied: the research gives no finer order |

