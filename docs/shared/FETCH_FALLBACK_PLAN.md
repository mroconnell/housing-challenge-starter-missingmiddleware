# City data: fetch, saved copy, or leave out (design v1, 2026-12-10, for audit review; not built)

## Ryan's decisions (2026-12-10)

- **Ask:** "if a city changes its page we omit that city from the model and throw a flag".
- **Order:** for cities whose terms allow a copy, public records with no ban included: live fetch, then a locked saved copy, then leave the city out. Ryan: "a great fallback order".
- **Flag text:** when the saved copy is used, the flag says "using saved copy", not "built without [city]".
- **Organizers' rule:** data must be acquired automatically. A copy may be rehosted only where the terms allow redistribution.

## Order for each city source

1. **Live fetch** from the city's own portal, by script (as now).
2. **Shape check** of what came back. It fails if any of these is true:
   - the request failed;
   - the page is HTML where data was expected;
   - an expected column is missing;
   - the row count is outside 0.5 to 2 times the last good fetch's count, for a whole-city layer.
3. **On failure, the saved copy**, if the source's terms allow one (the `copy_allowed` column below). The copy is a GitHub release file with a fixed date and SHA-256 checksum, recorded in the repository. It is checked against its checksum before use.
4. **No copy allowed, or the copy fails its checksum:** leave the place out, and record the reason and date.

## What is saved, and where

- **Only what the model reads.** Trimmed columns: lot id, lot shape or point, land area, use code, unit counts, permit id, dates and units.
- **Never saved:** owner names, mailing addresses or site addresses.
- **Where:** one release, `city-data-<date>`, with one file per source plus a manifest (source URL, access date, terms, checksum). Nothing goes in the code tree. Ryan approved publishing trimmed lot-level copies for this fallback (2026-12-10).
- **The credits page** lists each saved copy with the city as source and the terms that allow it.

## In the model

- **Status file:** each build writes `reference/fetch_status.csv`, with one row per place and source: live, saved copy (with its date) or left out (with the reason).
- **Saved copy:** the place is used as normal.
- **Left out:** the reform's model runs without the place. For TOD, the 11-place average and the fake-stops range are built from the places that remain.
- **Stop rule:** the build stops, rather than publish a thin estimate, if TOD has fewer than 8 of its 11 places. Each reform sets its own minimum; ADU and middle housing set theirs.

## In the tool

- **Status strip on the affected reform:**
  - "Using saved copy: Charlotte (saved 10 December 2026; the city's page did not answer on <date>)."
  - "Built without Charlotte: its data page changed on <date>. The estimate uses the other 10 places."
- **How sure and the credits page:** these list the same.

## Early warning

- **A monthly GitHub Action** runs steps 1 and 2 only, with no model run.
- When a source fails, it opens one issue per source, or comments on the open one.

## Terms check (before any copy is published)

- **One row per source** in `reference/fetch_sources.csv`, with these columns:
  - source and URL;
  - terms text;
  - date the terms were read;
  - `copy_allowed` (yes for an open licence, public domain, or a public record with no ban on redistribution; no otherwise).
- **No release file without a yes:** a test checks that no release file exists without one.
- **Current candidates, TOD's 11 places:**
  - Seattle, Austin, Portland, Denver, Salt Lake City: open licence or public domain;
  - New York, Chicago, Cook County, Philadelphia, Saint Paul, Charlotte (Mecklenburg): public records, no ban found. Each to be re-read and dated before release.

## Order of work

1. TOD wiring.
2. A shared module, `missing_middleware/fetch_status.py`, that ADU and middle housing then use for their own city sources.
3. The ADU and middle housing threads wire in their places and set their own minimums.

## Audit fixes (v2, 2026-12-10)

From audit/fetch_fallback_plan_review_2026-12-10.md: "clear to build with 6 fixes". These override the sections above where they differ.

1. **Silent value changes.** Besides the shape check, compare the model's inputs (units by year and by window, per place) with the last good fetch.
   - Any changed year is flagged as a revision, the same rule ADU uses.
   - A revision does not drop the place. It is shown on How sure, with the old and new figures.
2. **Saved copies come from the scripted fetch only.** Each copy's manifest records:
   - the script and its commit;
   - the fetch time (UTC);
   - the source URL;
   - the checksum.
3. **Licences stay with the data.** Each release file keeps its source's licence; the repository's Apache-2.0 does not cover city data.
   - The release manifest and the credits page state each copy's terms.
   - Each CC BY credit line is shown with its copy.
4. **The basis for each copy is recorded as its own value.** `fetch_sources.csv` gets a `copy_basis` column, with one of three values:
   - `open licence`;
   - `public domain`;
   - `public record, no ban (owner ruling 2026-12-10)`.

   The third is Ryan's ruling, not a licence, and is shown as such.
5. **Conventions are named as conventions.** The 0.5–2 times row-count band and the 8-of-11 stop rule are conventions, not estimates. When a place is left out, the tool shows today's figure beside the new one.
6. **Scope of Ryan's approval.** He approved lot-level copies as **GitHub release files only**. The code tree still holds no lot rows, no parcel ids, no owner names and no addresses.
