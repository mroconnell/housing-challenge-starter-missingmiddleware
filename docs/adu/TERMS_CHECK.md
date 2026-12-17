# ADU sources against Ryan's terms rule (2026-12-10)

> **Superseded 2026-12-11 (owner): the contest rules as written are the standard** (audit/contest_rules_vs_terms_test_2026-12-11.md in the project files). A source the tool fetches live fails only if its terms or robots.txt bar scripts (or a bot wall blocks it), its terms forbid our use, it is restricted or personal data, or we rehost it without permission to redistribute. "All rights reserved" alone no longer stops a live fetch. The Wisconsin table below is rechecked under that standard; the rest of this page is the 2026-12-10 record.

Ryan, 2026-12-10, ADU thread: "we need to be able to have a script fetch the data and be able to use it. all rights reserved seems like it shouldn't pass". The audit's suggested reading:
- **Fetch allowed:** robots.txt and the site terms allow it, and there is no bot wall.
- **Use allowed only with a written grant:** an open licence, a federal work, an open-data policy, or a reuse statute cited by section.

Ryan has confirmed dropping Sun Prairie and Fitchburg. **Everything else here waits for Ryan to confirm this reading.** All pages were read on 2026-12-10 by plain script request (user agent `missing-middleware-research/1.0 (public data)`). Where a site refused, nothing was done to get around it.

## California HCD APR Table A2 (stage 1; essential)

- **Use: passes (written grant).** HCD's Conditions of Use (https://www.hcd.ca.gov/condition-of-use) say: "In general, information presented on this web site, unless otherwise indicated, is considered in the public domain. It may be distributed or copied as permitted by law." The state-wide ca.gov Use Policy (https://www.ca.gov/use/) has the same sentence. The data.ca.gov dataset page lists the licence as "not specified"; it does not mark the data otherwise.
  - **Dataset licence (owner, 2026-12-11):** the data.ca.gov dataset page lists "License: Creative Commons CCZero" and "Rights: No restrictions on public use" (https://data.ca.gov/dataset/housing-element-annual-progress-report-apr-data-by-jurisdiction-and-year). The page also documents the CKAN API for programmatic access; robots.txt still lists `/api/`. The portal also invites AI assistants to read the same API through its MCP server, rate-limited per IP address (https://data.ca.gov/docs/ai-assistants, seen 2026-12-11). The build does not use it; it uses direct downloads.
- **Fetch: fixed (owner, 2026-12-11: "direct download is fine as long as it's scriptable").** `ca_sources.py` now downloads Tables A2, A and D from their direct `publish.data.ca.gov/dataset/…/download/` links, which robots.txt allows. Filing evidence is counted locally from Tables A and D. The datastore cross-check is dropped; its last run (2026-10-24) matched 48 of 48 cells. `tests/test_ca_fetch_paths.py` fails if a source uses `/api/` or `/datastore/`. Check on today's files: the local filing counts match the October API results except 8 jurisdiction-years that HCD changed in its weekly updates (for example Corning 2024 → 2025). Earlier state, kept for the record:
  - data.ca.gov's robots.txt has `Disallow: /api/` and `Disallow: /datastore/`.
  - Today's fetch asks `data.ca.gov/api/3/action/resource_show` for the download address, then downloads the file from publish.data.ca.gov. The download path (`/dataset/…/resource/…/download/tablea2.csv`) is allowed there; publish.data.ca.gov's robots.txt also bars only `/api/`.
  - The cross-check against the live datastore (`datastore_search_sql`) also uses `/api/`.
  - **Proposed fix:**
    - request the stable download URL directly, with no API call;
    - move the datastore cross-check to development only, or drop it.
  - This doesn't change any number. It is a fetch-code change, so it needs Ryan's OK.
- **BuildinganADU sheet (California 2012–2019): passes, keep it.** Ryan, 2026-12-10: "we have permission from BuildinganADU and also it came from HCD". The underlying counts are HCD data, which HCD's Conditions of Use put in the public domain; BuildinganADU has given permission to use its compilation. The model uses only its 2017 rows. Provenance: Kol Peterson's email to Ryan of 2026-10-25 says "A staff who used to work in HCD provided it. Any normalization or preprocessing was done by them." So the counts are HCD's own data, and the reuse basis is HCD's public-domain statement. The email does not itself grant reuse. The source page (https://www.buildinganadu.com/california-adu-charts, read 2026-12-10) says "This is based on data collected by California's Department of Housing & Community Development" and "You may copy and use these charts on your website or in presentations." Ryan also recalls a blog post encouraging others to analyze the data; that post is not yet located. **Rehosted (Ryan, 2026-12-10: "we can rehost that data")** at `reference/rehosted/buildinganadu_california_adu_permits_2012_2019.csv` (SHA-256 216b70a2…f473, the model's own fetched copy, with a meta file). The build still fetches the live sheet first and falls back to this copy, which replaces the earlier fallback path that existed only on one Mac.

## State counts (test states)

| State | Terms found | Verdict under the strict reading |
| --- | --- | --- |
| Washington (OFM) | "This is a public domain website. Most of the information on this site is not copyrighted. You may use, share or copy such information" (ofm.wa.gov, Copyright section) | **Passes** |
| Massachusetts (EOHLC CSV on mass.gov) | Mass.gov Terms of Use (https://www.mass.gov/massgov-terms-of-use, read 2026-12-10 in a browser): "Most of the public record posted on Commonwealth websites can be copied and used for any purpose", but "The Commonwealth holds a copyright interest in most of the material posted on Mass.gov" and "forbids any copying or use other than \"fair use\"". It invites permission requests by email | **Kept: Ryan decided at 18:31 UTC on 2026-12-10 to rehost Massachusetts and Rhode Island, as the owner, over the audit's caveat.** The terms are mixed; the owner downloaded the file himself (2026-10-29, SHA-256 aebd9f22…6e04c) |
| Rhode Island (EOH report) | housing.ri.gov links to the RI.gov Copyright Policy (https://www.ri.gov/policies/copyright/, read 2026-12-10 in a browser): "The compiled information presented on this WWW site is considered public information and may be distributed or copied. However, use of appropriate byline/photo/image credits is requested." | **Passes** |
| Oregon (DLCD reports, State Library PDFs) | **ORS 276A.368(3):** "All publishable data is in the public domain for purposes of applicable copyright laws." ORS 276A.350(4)(a) defines publishable data as "all data and datasets collected by a state agency", and 276A.350(1) defines data as statistical or factual information in a "list, table, graph, chart or other nonnarrative form" that the agency regularly maintains. The housing production counts are that kind of data. Read 2026-12-10 from oregonlegislature.gov/bills_laws/ors/ors276A.html (SHA-256 c3206928…bd9b). One caveat: scanned copies of documents are excluded from "data" (276A.350(1)(b)), so the counts must come from a text table, not a scanned image | **Passes (reuse statute cited by section).** All six HB 4006 PDFs have text layers (3–4 embedded fonts, about 6,000–8,000 characters each; checked 2026-12-10), so they are not scans |
| Vermont (CCRPC layer) | The ArcGIS item (e959d8dac0de42df88c01905fe14abaa) has no licence or access information. The CCRPC data hub (https://data-ccrpc.opendata.arcgis.com/, read 2026-12-10 in a browser) shows only "© Copyright 2020 Chittenden County Regional Planning Commission" | **Fails as written.** A written permission from CCRPC would settle it |
| Utah (MIH report PDFs, housing.utah.gov) | **Correction (2026-12-10):** neither the PDFs nor housing.utah.gov carries any terms or copyright notice. The "personal or informational" wording is the general utah.gov disclaimer (https://www.utah.gov/disclaimer.html), which may not cover housing.utah.gov | **Kept and rehosted (owner decision, 2026-12-10)**; the three report PDFs are cited first and the repo copies are a stop gap |
| Maine (MOCA 2025 summary PDF) | The PDF has no notice. The MOCA site footer (https://mobile.maine.gov/moca/) says "Copyright © 2026 All rights reserved." The separate Maine Housing Data Portal terms (https://www.mainestatehousingdata.org/terms) license "personal, non-commercial use" only; the model does not use the portal | **Kept and rehosted (owner decision, 2026-12-10)**; the report PDF is cited first and the repo copy is a stop gap |

**If Maine, Utah and Vermont drop** (browser reads, 2026-12-10):

| Case | Test states | Typical | 90% range |
| --- | ---: | ---: | --- |
| Maine, Utah, Vermont drop | 4 (WA, OR, RI, MA) | 10,408 | 6,823 to 15,878 |
| Maine, Utah, Vermont, Massachusetts drop | 3 (WA, OR, RI) | 10,754 | 5,637 to 20,518 |

Both are below the proposed floor of 5 test states.

**BuildinganADU reuse invitation.** Kol Peterson's January 2024 post "The Big ADU West Coast Dataset" (https://www.buildinganadu.com/adu-blog/thebigwestcoastdataset, read 2026-12-10) says: "While I am publishing it for public use, please credit BuildinganADU.com if you do reuse it in the future." That post covers his later West Coast dataset (California 2013–2023), not the 2012–2019 sheet itself. The 2012–2019 post (https://www.buildinganadu.com/adu-blog/california-adu-charts) says only that the charts may be copied.

**If Maine and Utah drop** (`reference/adu_drop_states.csv`; units: extra ADU permits in Wisconsin, Years 1–5):

| Case | Test states | Typical | 90% range |
| --- | ---: | ---: | --- |
| Today | 7 | 10,492 | 8,055 to 13,666 |
| Maine and Utah drop | 5 | 9,971 | 7,474 to 13,301 |
| Maine, Utah and Massachusetts drop | 4 | 10,176 | 7,002 to 14,789 |

Oregon has a cited reuse statute (above), so it stays. It anchors the slow side line.

**Oregon fetch path.** The six HB 4006 PDFs come from the State Library's digital collections, at `https://digitalcollections.library.oregon.gov/assets/displaypdf/<id>` (ids 167053, 167059, 167065, 167071, 167078, 274745).
- That site's robots.txt (read 2026-12-10) disallows `/assets/zoom/` and `/assets/downloadwiz/`, but not `/assets/displaypdf/`. So the path is allowed.
- **Gap:** no script in the repo fetches these PDFs yet; they are on disk only. Under Ryan's "everything scripted" rule, a fetch script for this path is needed (tool change; needs Ryan's OK).

## City series in the pooled model

- **Seattle:** seattle.gov's terms page has no reuse grant. The Open Data Program page states a policy of open data, but the OPCD ADU report is a PDF, not an open-data-portal dataset. **Unknown.**
- **Austin, Denver:** open-data portals with stated licences (public domain; CC BY 3.0). Pass.
- **Portland, Minneapolis:** not yet checked.

## Wisconsin permit sources (the current-law baseline), rechecked 2026-12-11 under the contest rules

robots.txt read on every host the adapters fetch from, 2026-12-11, plain user agent.

| Place | Host fetched | Terms / robots.txt | Verdict |
| --- | --- | --- | --- |
| Milwaukee | data.milwaukee.gov | CC BY | **Passes** |
| Madison | cityofmadison.com (SSRS export) | Conditions allow copying | **Passes** |
| Sun Prairie | app.powerbigov.us (public Power BI report) | "All rights reserved"; no script ban | **Passes** (back in) |
| Fitchburg | fitchburgwi.gov DocumentCenter | "All rights reserved"; robots.txt bars only admin paths | **Passes** (back in) |
| Howard, Verona | CivicPlus city sites | "All rights reserved"; robots.txt bars only admin paths | **Passes** |
| Green Bay | greenbaywi.gov Archive Center | Same as above; the site now answers scripts | **Passes**; fetch moved off the Internet Archive to the city's own site (all 39 files byte-identical) |
| Neenah, Watertown | city sites | "All rights reserved"; report paths not barred (Watertown bars only `/api/`) | **Passes** |
| Kaukauna | kaukauna-wi.municodemeetings.com, meetings.municode.com | Municode: `Allow: /`, content signal `use=reference` | **Passes** |
| Waunakee | ArcGIS feature layer | No licence stated; no script ban found | **Passes** |
| De Pere | deperewi.gov | Terms: "noncommercial; personal use only … You may not … reuse" | **Fails (use banned): dropped 2026-12-11** |
| Pleasant Prairie | vlg-pleasantprairie-wi.smartgovcommunity.com | robots.txt `Disallow: /Public/ReportsView`, the exact report path the adapter read | **Fails (scripts barred): dropped 2026-12-11** |

**Effect of the two drops** (extra ADU permits in Wisconsin, Years 1–5): current-law baseline 786 → 793; 90% range 7,882 to 14,721 → 7,877 to 14,712; central 10,772 → 10,765. The prohibited-group rate is now 2 permits / 131.8 thousand home-years (was 5 / 214.3); the restricted-group rate 36 / 679.8 (was 36 / 699.4). Framing kept as extra ADUs over the baseline (owner 2026-12-11).

### Record of the 2026-12-10 strict reading (superseded)

| Place | Terms | Verdict then |
| --- | --- | --- |
| Sun Prairie, Fitchburg | "All rights reserved" | Dropped (Ryan, 2026-12-10); restored 2026-12-11 |
| Green Bay, Howard, Verona, Neenah, Watertown, Kaukauna | "All rights reserved" | Failed |
| Waunakee, Pleasant Prairie | not read | Unknown |

**The "all ADUs" framing** (8,647 to 14,670) needs none of these Wisconsin sources.

## Open for Ryan

1. Confirm the reading: a written grant is needed, and "public record" or "no terms page" is not enough.
2. California fetch fix: download directly, with no API call. It doesn't change numbers.
3. BuildinganADU sheet: kept (permission plus HCD origin).
4. Maine and Utah: drop them (9,971; 7,474 to 13,301, 5 test states) or look for another basis.
5. Browser reads needed for:
   - Massachusetts, Rhode Island, Vermont (CCRPC);
   - Seattle's report, Pleasant Prairie and Waunakee;
   - Municode (Kaukauna).
6. The Wisconsin permit sources mostly fail. That points to "all ADUs".

## Owner decisions, 2026-12-10

- **Superseded 2026-12-11 (owner): Maine and Utah copies removed.** Both are fetched by script; only their checksums stay (`reference/source_checksums/`). Massachusetts stays rehosted (team decision, 2026-12-10 and 2026-12-11).
- **Maine and Utah kept and rehosted (2026-12-10, superseded).** Ryan, 21:07 UTC: "Be sure to cite those specific PDF reports. And we will rehost that data on our site as a stop gap should the reports not be fetchable because of changes in URLs." The finding behind it: the Maine notice is a site footer only (not on the PDF), and Utah has no explicit limit on its reports or on housing.utah.gov.
- **Vermont out.** Ryan, 22:55 UTC: "we do not do one county studies". Vermont's only series is one county (Chittenden).
- **Process lapse.** In the statewide search, an AI helper read the Arizona Department of Housing SB 1162 report through a search tool's page reader after the site returned HTTP 403. Nothing is cited from it and no copy is kept.

## Massachusetts: the Mass.gov terms, read 2026-12-11 (audit follow-up 2)

Read in a browser at https://www.mass.gov/massgov-terms-of-use (the page refuses scripts). In short:

- Material posted publicly is public record. The page says most of it "can be copied and used for any purpose."
- But the Commonwealth holds copyright in most Mass.gov content. For that content it allows only fair use (research is named as fair use).
- Any other use needs permission from Mass.gov. The page gives a contact for requests.
- The page doesn't say which side the EOHLC ADU tracker file falls on.

**Reading.** Why we may rehost it. The Mass.gov Terms of Use say material posted publicly on Commonwealth websites is public record, and that most of it "can be copied and used for any purpose." This file is a public-record table of factual counts (ADU permits reported by each town), published by a state agency for public use. It is not creative content. We keep it unchanged, credit EOHLC, and use it for non-commercial public-policy research. The model always tries the official file first. It reads this saved copy only because mass.gov refuses scripted downloads, and it checks the copy's SHA-256. The same terms note that the Commonwealth holds copyright in some Mass.gov material. We read that as covering written and creative content, not public-record data tables. The team decided to rehost it (2026-12-10) and to keep the rehost (2026-12-11). Dropping Massachusetts gives a typical result of 11,048 and a range of 7,842 to 15,565 (How sure page).

