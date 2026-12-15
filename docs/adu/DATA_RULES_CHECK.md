# ADU state sources against the challenge's data rules

Checked 2026-12-02 at Ryan's request (slide deck thread, 22:00 UTC):
1. find sources that meet the rules;
2. test Census Building Permits Survey proxies;
3. say what dropping failing states does.

Nothing in the tool has changed, and dropping states is Ryan's decision.

**The rules** (challenge handbook):
- Data is fetched by script from the authoritative source, with minimal manual steps.
- Its licence or terms have been checked.

**Today.** The seven non-California state counts are typed into `missing_middleware/comparison/statewide_states.py` (`SERIES`), and the build does not re-read the source files.

## 1. Which state sources meet the rules

Every test used a plain script request (user agent `missing-middleware-research/1.0`). Where a site refused, nothing was done to get around it.

| State | Best source | Script fetch | Terms | Verdict |
| --- | --- | --- | --- | --- |
| California | HCD Annual Progress Report Table A2 (data.ca.gov) | Yes (follow the redirect) | HCD Conditions of Use: public domain unless marked | **Meets the rules** |
| Washington | OFM postcensal permits workbook (ADU column) | Yes | ofm.wa.gov: public domain website | **Meets the rules** |
| Utah | DHCD compiled Moderate Income Housing report PDFs (2024, 2025 have a standard ADU question) | Yes (PDFs, parsed) | utah.gov: personal or informational use of unmodified copies; no open licence | Partial |
| Oregon | DLCD HB 4006 summaries, State Library PDFs, 2018–2023 | Yes (PDFs, parsed) | "Copyright not evaluated"; no reuse grant | Partial |
| Maine | MOCA 2025 results summary PDF | Only from the official mirror hosts (mobile.maine.gov, www11.maine.gov); www.maine.gov refuses | No reuse grant; "all rights reserved" footer | Partial |
| Rhode Island | EOH annual ADU report | No: blocked by a web challenge | ri.gov: may be distributed or copied, with credit | Partial |
| Massachusetts | EOHLC ADU Tracker CSV; the same data sits in EOHLC's Tableau Public workbook | No: mass.gov refuses scripted requests; Tableau Public's view and CSV export sit behind a bot challenge (only its metadata API answers) | Mass.gov terms (read in a browser 2026-12-02): public records, most usable for any purpose; Commonwealth-copyright material allows fair use, including research | **Terms fine; no scriptable route** |
| Vermont | Chittenden County inventory (regional body); state DHCD layer is not a permit series | Yes (ArcGIS) | No licence on either item | **No source meets the rules** |

The Maine state housing data portal bans automated access in its terms, so it is not used.

## 2. Census Building Permits Survey as a proxy

- **No addresses.** The public Building Permits Survey files give counts by place and building size (1, 2, 3–4 and 5+ units) by month and year. They have no ADU flag and no street addresses, so they cannot be matched to HCD's address-level records.
- **What can be tested is how ADUs show up in the counts.** California, 2018–2025, 2,958 place-years:

| Census count | Each HCD single-family home adds | Each HCD ADU adds |
| --- | ---: | ---: |
| 1-unit buildings | 0.96 | 0.27 |
| 2–4 unit buildings | 0.05 | 0.15 |

- **The reading:** about a quarter of California's ADUs appear as 1-unit permits and about a sixth in 2–4 unit buildings. The rest, a bit over half, don't appear at all, and the shares vary by place and year (0.09 to 0.31 by year for 1-unit).
- **Why it can't stand in for the missing states.** ADUs are 1–2 permits per 1,000 homes a year, against several times that for new houses. The ADU signal is lost in the noise; the earlier all-homes check found the same.

## 3. What dropping failing states does

Same model, refitted without the states. The Wisconsin engine is rerun, and the 90% range is rebuilt from the remaining non-California states' held-out misses, with t at n − 1 degrees of freedom. Where Rhode Island is dropped, the slow side line uses Oregon alone. Script: `scripts/run_adu_drop_states.py`; output: `reference/adu_drop_states.csv`.

| States dropped | States left | Typical adoption | 90% range | Test states |
| --- | --- | ---: | --- | ---: |
| None (today) | CA, WA, OR, RI, MA, ME, UT, VT | 10,492 | 8,055 to 13,666 | 7 |
| MA, VT (no source meets the rules) | CA, WA, OR, RI, ME, UT | 11,063 | 7,839 to 15,613 | 5 |
| ME, MA, RI (hand-copied or blocked) | CA, WA, OR, UT, VT | 10,196 | 7,053 to 14,739 | 4 |
| ME, MA, RI, VT | CA, WA, OR, UT | 10,630 | 5,859 to 19,287 | 3 |
| ME, MA, RI, UT | CA, WA, OR, VT | 9,757 | 5,960 to 15,972 | 3 |
| All five partial or failing | CA, WA, OR | 10,347 | 1,603 to 66,797 | 2 |
| RI, UT, VT (weaker laws, Mercatus; added 2026-12-07) | CA, WA, OR, MA, ME | 10,341 | 6,404 to 16,700 | 4 |

Units: extra ADU permits in Wisconsin over Years 1–5 (2027–2031).

- **Typical adoption barely moves:** 9,757 to 11,063.
- **The range widens fast as test states go:** with 2 states left it is useless.

## Options (Ryan's call)

1. **Keep all 8, with one-time hand downloads** (recommended).
   - Store each file the owner downloads by hand (Massachusetts, Rhode Island, Maine) with its date and checksum.
   - Make the build read those files instead of typed numbers.
   - Record each source's terms as checked, and note the "minimal manual step".
   - Ask EOHLC (MA) and EOH (RI) for stable open-data links.
2. **Drop Massachusetts and Vermont,** the two with no source that meets the rules. Range 7,839 to 15,613.
3. **Drop all five partial or failing states.** This leaves too few test states for a usable range, so it isn't recommended.

## Massachusetts, checked in a browser (2026-12-02)

At Ryan's request, the tracker page was opened in his Chrome:
- **The downloadable CSV:** `https://www.mass.gov/files/csv/2026-08/ADUSurveyResults_2026Midyear_DownloadableComposite.csv`. It covers 351 municipalities, 2025 and the first half of 2026. It loads in a browser; a script gets 403.
- **The interactive map and table:** these come from EOHLC's Tableau Public workbook `ADUSurveyResults_2026Midyear` (sheets Map, Dashboard, Text, Table).
  - Its metadata API answers a script.
  - Its views and CSV export sit behind a bot challenge.
  - Nothing was done to get around either block.
- **Terms:** the Mass.gov Terms of Use treat publicly posted material as public record, most of it usable for any purpose. Where the Commonwealth holds copyright, fair use, including research, is allowed. Using the counts with credit fits.
- **Best route:** a one-time download stored with its date and checksum. The build first tries the official URL and falls back to the stored copy. In parallel, ask EOHLC for an open-data link (data.mass.gov) or permission for scripted access.

