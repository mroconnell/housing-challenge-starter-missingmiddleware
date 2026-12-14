# TOD study set under the terms rule: plan (draft, 2026-12-11; for the audit, then Ryan)

## Why this plan

- **Ryan's terms rule (2026-12-10)** removes some places from the 11. The audit (2026-12-11) drops Charlotte and New York. Philadelphia is kept on Ryan's ruling (Executive Order 1-12). New York can come back only if its before-years lots are rebuilt under their own plan.
- **The audit's warning:** adding new places now, after the 7-place and drop results are known, could tune the set to the answer.
- **This plan fixes three things before any run:**
  - one inclusion rule;
  - a commitment to include every place that passes;
  - a "post hoc" label on the new set, shown beside the surviving original places alone.

## The inclusion rule (one rule, set before results)

The rule is the option D group rule (`docs/tod/OPTION_D_CANDIDATES.md`, owner request of 2026-11-02, written before any of this), plus the terms rule. A place is in if all of these hold:

1. **District-sized:** under 30% of lot land within ¼ mile of the reform stops is upzoned.
2. **City-mapped:** the city mapped the station areas itself, not owner by owner.
3. **By right:** apartments at least partly by right (design review or a bonus is allowed).
4. **Dense enough:** at least about 15 homes per acre allowed.
5. **Data:** homes by lot and year for about 6 years before and 5 after, plus lots and the reform area, all fetched by script.
6. **Terms:** every source passes the terms rule (a written grant, cited).
7. **Transit:** rail or rapid transit (including busways) at or near the reform stops. Whether service was running in the window is a trait, not a test (as for Salt Lake City and Saint Paul today).

- **Already traits, not tests:** affordability rules, rail opening mid-window, and former industrial land.
- **Chicago exception:** Chicago 2015 fails tests 2 and 3. It is in the 11 by the size rule (it is not station-targeted). It stays, as today, and is flagged.

**Commitment:** every place that passes goes in, whatever its effect. No place is left out after its result is seen.

## Every candidate, with the verdict

- **Coding source:** codes come from `OPTION_D_CANDIDATES.md`, coded 2026-11-02, before these results. A place marked "to code" is coded under this rule before its lot table is run.
- **Measuring rule:** where a district share is still unmeasured, it is measured with the script already used for the 11 before any effect is computed.

| Place | Verdict | Reason |
|---|---|---|
| Chicago 2015, Denver 2018, Portland 2020, Seattle Mount Baker 2014, Seattle Othello 2012, Salt Lake City 2010 | **In** (original) | Pass; terms pass |
| Austin 2009 | **In** (original, source swap) | Lots move to the city's public-domain land-use layer. The appraisal-district caveat is Ryan's call |
| Saint Paul 2011 | **In** (original, source swap) | Homes move to the Met Council permit survey (public domain); lots to the Metro 7-county parcels (public domain) |
| Philadelphia | **In** (original) | Owner ruling 2026-12-11: use the data and cite Executive Order 1-12 (data published "without restrictions that would impede re-use"). The dataset notice still says "reserves all rights"; this is recorded |
| Charlotte 2019 | Out | Terms: no clean homes source |
| New York (23 rezonings) | Out unless rebuilt | Terms: before-years lots only on the "All rights reserved" archive |
| Seattle Roosevelt 2012 | Later round | It passed the group rule on 2026-11-02 but was kept out of training that day (commit af4fdd01, "exploration B"). Its effect has since been computed and seen several times (for example 275.7 extra homes per 100 lot acres a year, `CAUSAL_FRAMEWORK_PLAN.md`). Its rail opened 2021, so there was no stop during the window. Its unit count check (+79 vs about 600–880) is open. Adding it now would be post hoc |
| Seattle U District 2017 | Later round | Not in the 2026-11-02 review. Share unmeasured; mandatory affordability is a trait |
| Los Angeles Warner Center 2013 | Later round | Not in the 2026-11-02 review. Busway (counts under test 7). Thin comparison land |
| Los Angeles Cornfield Arroyo Seco 2013 | Later round | Not in the 2026-11-02 review. Mostly industrial (a trait) |
| Toronto Eglinton 2014 | Out | Fails test 5: the lot list must be rebuilt by hand from by-law diagrams |
| Minneapolis Hiawatha 2008–12 | Out | Fails test 5: unit counts start in 2010 |
| Ottawa TD 2012 | Out | Fails test 1 (broad) and test 5 (0–2 before years) |
| Phoenix 2015 | Out | Fails test 2 (owner by owner) |
| Raleigh 2024 | Out | Fails test 5 (too new) |
| New Rochelle 2015 | Out | Fails test 1 (broad) |
| San Francisco Market & Octavia 2008 | Out | Fails test 1 (broad) and test 3 (partly discretionary) |
| White Flint 2010, Tysons 2010 | Out | Fails tests 1 and 2 |
| Bellevue BelRed 2009 | Out | Fails test 1 (about 50% of land) and test 6 (terms) |
| Honolulu 2017, Los Angeles TOC 2017, San Diego 2021, Chicago 2022 | Out | Fail test 1 (52–100% of land) |
| Portland Mixed Use Zones 2018; Denver 61st & Peña 2016; San Francisco Balboa Park 2009 and Glen Park | Later round | Raised 2026-12-11, after the results |
| All other rows of `reference/tod_cases.csv` | Out | See `docs/tod/TOD_PLACES_CONSIDERED.md` for each reason |

## Decision for this round (2026-12-11)

- **No new places in this round.** With Philadelphia kept, 9 original places survive, above the 8-place stop rule.
- **All 8 places raised on 2026-12-11 go to a later round together:**
  - Roosevelt, U District, Warner Center and Cornfield;
  - Portland Mixed Use Zones, Denver 61st & Peña, and San Francisco Balboa Park and Glen Park.
- **A later round needs:** each place coded under the rule from cited documents, with the share from the existing script, and that coding committed before any effect is computed.
- **Charlotte and New York wait on Ryan's choice of standard.**
  - If he adopts the contest's rules as written (audit, 2026-12-11), both come back. New York's archive files can be fetched by script from DCP. Charlotte comes back only if Ryan accepts its non-commercial clause.
  - Both are original places, so bringing them back is not a post hoc pick.

## Standard adopted (owner, 2026-12-11, 00:59 UTC)

- Ryan: "yes use contest rules, as we should be doing in every one of these scenarios".
- **The contest-rules test now applies** (audit, `audit/contest_rules_vs_terms_test_2026-12-11.md`). A source fetched live fails only if:
  - it bars scripts;
  - it forbids our use;
  - it is restricted, sensitive or personal data;
  - or we rehost it without permission to redistribute.
- **New York returns:** the DCP archive files are fetched by script. That makes 10 original places.
- **Charlotte** waits on the audit's reading of the contest rules on non-commercial licences.

## Later round started (owner, 2026-12-11, 00:57 UTC)

- Ryan, in reply to "later round, if wanted": "why later round if wanted. I want".
- **Order:**
  1. Code all 8 places raised on 2026-12-11 under the rule, from cited documents, blind to outcomes. Commit that coding before any effect is computed.
  2. Fetch the 7 places without lot tables by script.
  3. Build their lot tables; the audit reviews the code.
  4. Run.
- **Roosevelt** is labelled "effect already seen before coding".
- **Every place that passes is included,** whatever its effect.

## What gets reported

- **Two results side by side:**
  - the surviving original places alone (9: Chicago, Denver, Portland, Mount Baker, Othello, Salt Lake City, Austin, Saint Paul, Philadelphia);
  - the post hoc set: the 9 plus every place that passes the later round, labelled post hoc.
- **For each:** the central, the fake-stops range rebuilt, the detectable size, and the leave-one-out range for every place.
- **When the detectable size is above the effect,** the wording is "can't tell from the fake stops", not "no effect". No zero floor.
- **Stop rule:** 9 original places clears the 8-place stop rule.

## Wisconsin side (separate, and larger)

- **Milwaukee:** lots move to MPROP (CC BY).
- **Madison:** owner ruling 2026-12-11: use the city's layers and cite Madison General Ordinance 3.72 (open data). The ordinance's "image files, such as maps" exclusion is read as not covering vector data layers. This is recorded as the owner's reading

## Not done yet

- No code or numbers are changed. The audit reviews this plan first, then Ryan.

## Charlotte conditions (audit, 2026-12-11; pending Ryan's OK)

- Source: `audit/noncommercial_licence_check_2026-12-11.md`.
- **No contest rule bans non-commercial data.** Whether a cash-prize contest counts as "commercial" is unclear. Handbook line 117 leans toward allowing it.
- **If Charlotte is used:**
  - fetch it live only; no saved copy or rehost;
  - commit no files that hold only Charlotte data;
  - keep per-place Charlotte figures (per-place effects, leave-one-out rows) out of the published bundle, or label them CC BY-NC-SA;
  - flag "CC BY-NC-SA, non-commercial" in DATA_PROVENANCE and DISCLOSURES;
  - show results with and without Charlotte.
- **Office hours question:** "May a submission use CC BY-NC data fetched at build time, given the cash prizes?"

## Charlotte decision (owner, 2026-12-11 18:14 UTC)

- **Ruling:** "keep em in without a fallback if we can't do a fallback rehost."
- **Use:** Charlotte stays in, under the audit's conditions:
  - live fetch only;
  - no saved or rehosted copy, and no fallback;
  - no Charlotte-only files committed;
  - per-place Charlotte figures kept out of the bundle, or labelled CC BY-NC-SA;
  - flagged in DATA_PROVENANCE and DISCLOSURES;
  - results shown with and without Charlotte;
  - an office-hours question.
- **Why no fallback:** a rehosted copy would have to carry the NC and share-alike terms, which clash with the repo's open licence.
- **Correction (18:20 UTC):** the handbook does not require data to allow commercial reuse. The OSI licence rule covers code only, and the handbook says "The code license does not cover data. Each dataset keeps its own terms" (CHALLENGE_HANDBOOK.md line 116). A separately labelled CC BY-NC-SA fallback copy may therefore be allowed. The audit has been asked; until it answers, live fetch only.
- **Update (owner, 2026-12-11 18:29 UTC, "yes"):** a fallback copy is added, after the audit confirmed the handbook allows it. Location: `reference/rehosted/tod_charlotte/`, with its own LICENSE (CC BY-NC-SA 4.0), a credit README, and a note that Apache-2.0 does not cover it. It holds de-identified derived tables only: no parcel ids, coordinates, owners or addresses. Live fetch stays the default; the copy is used on `--use-fallback` or when the counted files are missing.

## Owner reading of "non-commercial" (Ryan, 2026-12-14, slides thread)

- **Reading:** entering an academic challenge with a nonprofit is not commercial use. Commercial use would mean selling the data.
- **Effect on Charlotte:** the tool's use of the CC BY-NC-SA data, and its NC-SA fallback copy, are read as non-commercial. This is recorded as the owner's reading, not legal advice.
- **The with- and without-Charlotte results stay reported.**
