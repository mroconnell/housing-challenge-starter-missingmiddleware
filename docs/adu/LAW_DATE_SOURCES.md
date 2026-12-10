# ADU law dates: where each one comes from

Written 2026-12-10 after Ryan's ruling: keep law timing, publish the law tables in the repo, and cite where each date came from, preferably published research. **No number has changed.** Where a source differs from the model, it is listed here for the audit and Ryan.

The model uses the date a law binds (`treatment_date`, or the effective date where no later compliance date applies). Each row says which kind of date it is.

## Published research checked

- **Mercatus, "A Taxonomy of State ADU Laws 2025" (Hamilton and Peterson, August 2025), Table A1.** It lists each state's laws by bill and **year only**, with no month or day. So it can confirm the bill and year, but not the date the model uses.
- **Pew, October 2026 ADU report.** Its site refuses scripted reads (HTTP 403), so it has not been checked. A browser read could add it.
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
| Utah | 2021-10-01 (ADU sections effective) | HB 82 (2021) | "§ 530: Internal ADUs (2023)" | **Year differs.** Mercatus cites the code section as it stood in 2023, not the 2021 bill. The model's date is HB 82's. Mercatus gives no earlier date |
| Vermont | 2020-10-12 (Act 179) | Act 179 (S.237, 2020); Act 47 (2023) | 24 V.S.A. § 4412 (2024) | **Differs.** Mercatus cites the statute as amended through 2024 (Act 47 and later). The model treats Act 179 as the reform, because Vermont has allowed one ADU by right since 2004 |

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
- **These set only the current-law rate groups (the 786).** Under "all ADUs" (version N) they leave the main numbers.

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
