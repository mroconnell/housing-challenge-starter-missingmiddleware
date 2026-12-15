"""Re-extract the ADU answers from the fetched Utah Moderate Income Housing (MIH) report PDFs.

Rebuilds the two team-derived extracts from the three PDFs fetched into data/raw/statewide_states/ut/
(me_ut_fetch.fetch_utah). Since 2026-12-11 neither the PDFs nor the extracts are committed; --check compares
the output with the SHA-256 recorded in reference/source_checksums/ut/:

* ut_mih_2023_adu_extracted.json  (2023 reports: list of {juris, known, bp, bp_num}; the four
  "Initial Reports" have no ADU questions and appear as {juris, bp_num: null})
* ut_mih_adu_building_permits_2024_2025_extracted.csv
  (juris, bp_2024, bp_2025, raw24, raw25, known24, known25, track25)

The original parser (pdftotext + regex, written in an earlier session) was lost; this script was rebuilt
to reproduce its committed output byte for byte (CSV) / parsed-equal (JSON). Where the original output
has quirks, they are reproduced on purpose and described below, so the committed files stay the record.

Text comes from poppler's `pdftotext` (no Python PDF dependency):
* 2023 reports: `pdftotext -layout`, one report after another (a report starts at "Type of Jurisdiction").
* 2025 reports: plain `pdftotext` (reading order); a report starts with its name at the top of a page.
* 2024 reports: the PDF is printed two report pages per sheet (1224 pt wide). Each sheet is read as
  its left half then its right half (`pdftotext -layout -x/-y/-W/-H` crops), so answers are not mixed
  with the facing page. Report names come from the 2024 table of contents, in page order.

Field rules (all years): an answer is the lines that follow its question, joined with single spaces,
up to the first blank line or the next line starting with "Total".
* raw24 / raw25: building-permit answer, first 100 characters.
* known24 / known25: "Total known number of ADUs recorded" answer, first 40 characters;
  track25 is the same 2025 answer cut at 50 characters (the original kept both cuts).
* bp_2024 / bp_2025 / bp_num: the count read from the building-permit answer by `count_from_text`
  (a leading whole number), unless OVERRIDES gives a value for that exact answer text.
* 2023 quirks kept from the original: `known` drops the first two lines of the answer and stops at a
  printed page number (so it is often blank or a fragment); `bp` skips printed page numbers and keeps
  "the previous year:" when a page break split it from its question. Only `juris` and `bp_num` are read downstream
  (missing_middleware/comparison/statewide_states.py: ut_reporting_lists).

Usage:
  uv run python scripts/extract_ut_mih_adu.py [--out DIR]   # default: a new temp directory
  uv run python scripts/extract_ut_mih_adu.py --check       # exit 1 unless output equals the committed files

Never writes into reference/source_checksums/ut (refuses that --out).
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import re
import subprocess
import sys
import tempfile
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW_UT = ROOT / "data" / "raw" / "statewide_states" / "ut"   # fetched by me_ut_fetch.fetch_utah
UT_DIR = ROOT / "reference" / "source_checksums" / "ut"       # checksums of the expected extracts (2026-12-11)
PDFS = {y: RAW_UT / f"mih_{y}_combined.pdf" for y in (2023, 2024, 2025)}
JSON_NAME = "ut_mih_2023_adu_extracted.json"
CSV_NAME = "ut_mih_adu_building_permits_2024_2025_extracted.csv"
CSV_COLUMNS = ["juris", "bp_2024", "bp_2025", "raw24", "raw25", "known24", "known25", "track25"]

# ---------------------------------------------------------------------------------------------
# Manual readings of free-text building-permit answers.
# Key: (report year, jurisdiction as written in that year's report, answer text exactly as extracted,
# i.e. the 100-character raw24/raw25 cut for 2024-2025 and the full `bp` text for 2023).
# Value: the count of ADU building permits the original extract recorded. An override applies only
# while the answer text is unchanged; a stale override is an error, not a silent fallback.
# Answers whose text gives no count (e.g. "N/A", "Unknown", a link) are left blank / null by the rule
# and need no entry.
# ---------------------------------------------------------------------------------------------
OVERRIDES: dict[tuple[int, str, str], int] = {
    # --- 2023 reports (`bp` text): the leading number is a year, a range label, or written as words ---
    (2023, "American Fork", "2022: 4"): 4,
    (2023, "Bluffdale", "2022 – none, 2023 – 4 building permits to construct an ADU"): 4,
    (2023, "Box Elder County", "2022: 2 - both for detached ADU's"): 2,
    (2023, "Orem", "2022-2023: 33; 2021-2022: 34"): 33,  # the 2022-2023 figure
    (2023, "Smithfield", "(1) detached ADU and (3) internal ADU’s were approved. All units, internal or "
                         "detached, required a building permit to alter the space."): 4,  # 1 + 3
    (2023, "Washington County", "(14) Report range 7/21/2022 thru 7/17/2023"): 14,
    (2023, "White City", "One building permit was applied for and issued."): 1,
    # --- 2024 reports (raw24, first 100 characters) ---
    (2024, "Cache County", "Of the 4 ADU’s with approved Zoning Clearances during the reporting period: "
                           "2 building permits have "): 2,
    (2024, "Cedar city", "Six permits have neem issued. Five permits for internal ADU’s and one for an "
                         "external ADU."): 6,
    (2024, "Centerville city", "Three (3) building permits have been approved for Accessory Dwelling Unit "
                               "construction within this d"): 3,
    (2024, "Summit County- Eastern County", "Eastern Summit County – 2 issued building permits, 1 pending, "
                                            "and 0 returned. Summit County’s Buildi"): 2,
    (2024, "Summit County- Snyderville Basin", "Snyderville Basin – 5 issued building permits, 2 pending, "
                                               "and 3 returned."): 5,
    # --- 2025 reports (raw25, first 100 characters) ---
    (2025, "Cache County", "There have been 4 ADU's issued zoning clearances and building permits issued in the "
                           "unincorporated a"): 4,
    (2025, "Cedar city", "There have been a total of eight (8) permits issued. These permits have either expired "
                         "or have not r"): 8,
    (2025, "Centerville city", "Two (2) building permits have been approved for Accessory Dwelling Unit "
                               "construction within this dat"): 2,
    (2025, "Smithﬁeld city", "There have been 7 new accessory apartments approved."): 7,
    (2025, "Summit County - Eastern County", "Between August 1, 2024 and July 31, 2025, 7 ADUs have been "
                                             "permitted in unincorporated Eastern Summi"): 7,
    (2025, "Summit County - Snyderville Basin", "Between August 1, 2024 and July 31, 2025, 20 ADUs have been "
                                                "permitted in unincorporated Snyderville "): 20,
    (2025, "White City", "There have been 3 building permits that have been issued to construct an ADU in "
                         "White City between A"): 3,
}

_NUM = re.compile(r"\d{1,3}(?:,\d{3})+|\d+")
_PAGE_NO = re.compile(r"\d+")


def count_from_text(text: str) -> int | None:
    """Count in an answer that starts with a whole number ("16", "1,111 - exterior entrances",
    "4 permits for new construction."). A leading 20xx year ("2022: 4") is a label, not a count.
    A leading "the previous year:" (question text that a page break separated from its question in the
    2023 reports) is skipped. Anything else gives None (left to OVERRIDES)."""
    text = text.removeprefix("the previous year: ")
    m = _NUM.match(text)
    if not m or re.fullmatch(r"20\d\d", m.group()):
        return None
    return int(m.group().replace(",", ""))


def read_count(year: int, juris: str, text: str, used: set) -> int | None:
    key = (year, juris, text)
    if key in OVERRIDES:
        used.add(key)
        return OVERRIDES[key]
    return count_from_text(text)


# ---------------------------------------------------------------------------------------------
# PDF text
# ---------------------------------------------------------------------------------------------
def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def check_pdfs() -> None:
    for year, pdf in PDFS.items():
        meta = json.loads((UT_DIR / (pdf.name + ".meta.json")).read_text())
        got = sha256(pdf)
        if got != meta["sha256"]:
            raise SystemExit(f"{pdf.name}: sha256 {got} does not match its .meta.json ({meta['sha256']})")


def pdftotext(pdf: Path, *opts: str) -> str:
    out = subprocess.run(["pdftotext", *opts, str(pdf), "-"], capture_output=True, check=True, timeout=600)
    return out.stdout.decode("utf-8")


def answer(text: str) -> str:
    """Lines from the start of `text` up to a blank line or a line starting with "Total", joined by spaces."""
    out = []
    for ln in text.split("\n"):
        s = ln.strip()
        if not s or s.startswith("Total"):
            break
        out.append(s)
    return " ".join(out)


def answer_after(section: str, question: str) -> str:
    m = re.search(question, section)
    return answer(section[m.end():]) if m else ""


# ---------------------------------------------------------------------------------------------
# 2023
# ---------------------------------------------------------------------------------------------
Q23_KNOWN = "Total Number of Accessory Dwelling Units in the Jurisdiction\n"
Q23_BP = "Total number of building permits to construct an ADU in the jurisdiction granted\n"
Q23_NEXT = "Total number of business licenses"


def _is_page_number(line: str) -> bool:
    """A printed page number in -layout text: digits alone on a line, indented (centred on the page)."""
    return line.startswith(" " * 10) and bool(_PAGE_NO.fullmatch(line.strip()))


def extract_2023(text: str, used: set) -> list[dict]:
    heads = list(re.finditer(r"(?m)^Type of Jurisdiction$", text))
    out = []
    for k, h in enumerate(heads):
        before = [ln for ln in text[:h.start()].split("\n") if ln.strip()]
        juris = before[-1].strip().lstrip("\f")
        sec = text[h.end():heads[k + 1].start() if k + 1 < len(heads) else len(text)]
        if Q23_KNOWN not in sec:  # Initial Reports carry no ADU questions
            out.append({"juris": juris, "bp_num": None})
            continue
        known_part, rest = sec.split(Q23_KNOWN, 1)[1].split(Q23_BP, 1)
        # known: original quirk -- skips the first two lines of the answer, then stops at the first printed
        # page number after some text
        known = []
        for ln in known_part.split("\n")[2:]:
            if _is_page_number(ln):
                if known:
                    break
                continue
            if ln.strip("\f").strip():
                known.append(ln.strip("\f").strip())
        # bp: lines after the question, "the previous year:" dropped only when it directly follows
        lines = rest.split(Q23_NEXT, 1)[0].split("\n")
        if lines and lines[0] == "the previous year:":
            lines = lines[1:]
        bp = [ln.strip("\f").strip() for i, ln in enumerate(lines)
              if ln.strip("\f").strip() and not _is_page_number(ln)]
        bp_text = " ".join(bp)
        out.append({"juris": juris, "known": " ".join(known), "bp": bp_text,
                    "bp_num": read_count(2023, juris, bp_text, used)})
    return out


# ---------------------------------------------------------------------------------------------
# 2024 and 2025
# ---------------------------------------------------------------------------------------------
Q24_BP = r"construct an ADU in the county or[\s\S]*?July 31, 2024:\n"
Q24_KNOWN = r"Total known number of Accessory Dwelling Units recorded as of the report[\s\S]*?submission date:\n"
Q25_BP = (r"Total number of building permits issued to construct an ADU in the county or\s*"
          r"municipality granted between August 1, 2024 and July 31, 2025:\n")
Q25_KNOWN = r"Total known number of Accessory Dwelling Units recorded as of the report submission\s*date:\n"


def sections(text: str, starts: list[int], names: list[str]) -> dict[str, str]:
    if len(starts) != len(names):
        raise SystemExit(f"found {len(starts)} reports but {len(names)} names")
    ends = starts[1:] + [len(text)]
    return {n: text[s:e] for n, s, e in zip(names, starts, ends)}


def extract_2024(pdf: Path) -> dict[str, dict]:
    raw = pdftotext(pdf)
    toc = re.findall(r"(?m)^(.+?) (\d+)$", raw[:raw.index("Equal Opportunity")])
    names = [n for _, n in sorted((int(p), n) for n, p in toc
                                  if n != "Program Summary" and not n.startswith("REPORTING"))]
    crop = ("-layout", "-y", "0", "-W", "612", "-H", "2000")
    left = pdftotext(pdf, "-x", "0", *crop).split("\f")
    right = pdftotext(pdf, "-x", "612", *crop).split("\f")
    text = "".join(a + "\f" + b + "\f" for a, b in zip(left, right))
    starts = [m.start() for m in re.finditer(r"Who is filling out this report\?", text)]
    return {n: {"raw": answer_after(s, Q24_BP), "known": answer_after(s, Q24_KNOWN)}
            for n, s in sections(text, starts, names).items()}


def extract_2025(pdf: Path) -> dict[str, dict]:
    text = pdftotext(pdf)
    heads = list(re.finditer(r"\f(.*)\nWho is filling out this report\?", text))
    secs = sections(text, [h.start() for h in heads], [h.group(1) for h in heads])
    return {n: {"raw": answer_after(s, Q25_BP), "known": answer_after(s, Q25_KNOWN)} for n, s in secs.items()}


def name_key(s: str) -> str:
    """Match 2024 report names to 2025 ones: "Vineyard town" = "Vineyard", "North Ogden" = "North Ogden city",
    "Summit County- Eastern County" = "Summit County - Eastern County", "Bluffdale" = "Bluﬀdale"."""
    s = unicodedata.normalize("NFKC", s).lower()
    s = re.sub(r"\s*-\s*", " - ", s)
    return re.sub(r" (city|town)$", "", s)


def build_csv(used: set) -> str:
    y24 = extract_2024(PDFS[2024])
    y25 = extract_2025(PDFS[2025])
    by_key = {name_key(n): n for n in y25}
    orphans = [n for n in y24 if name_key(n) not in by_key]
    if orphans:
        raise SystemExit(f"2024 reports with no 2025 match: {orphans}")
    k24 = {name_key(n): n for n in y24}
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(CSV_COLUMNS)
    for juris in sorted(y25, key=str.lower):
        n24 = k24.get(name_key(juris))
        a24 = y24[n24] if n24 else {"raw": "", "known": ""}
        a25 = y25[juris]
        raw24, raw25 = a24["raw"][:100], a25["raw"][:100]
        bp24 = read_count(2024, n24, raw24, used) if n24 else None
        bp25 = read_count(2025, juris, raw25, used)
        w.writerow([juris, "" if bp24 is None else bp24, "" if bp25 is None else bp25, raw24, raw25,
                    a24["known"][:40], a25["known"][:40], a25["known"][:50]])
    return buf.getvalue()


def build() -> dict[str, str]:
    """Return {file name: file text} for both extracts."""
    check_pdfs()
    used: set = set()
    j = extract_2023(pdftotext(PDFS[2023], "-layout"), used)
    files = {JSON_NAME: json.dumps(j, indent=1), CSV_NAME: build_csv(used)}
    stale = set(OVERRIDES) - used
    if stale:
        raise SystemExit(f"overrides whose answer text was not found (stale): {sorted(stale)}")
    return files


def compare(files: dict[str, str]) -> list[str]:
    """Differences from the expected extracts: each file's SHA-256 against the one recorded in
    reference/source_checksums/ut/ (the extracts themselves are no longer committed, 2026-12-11)."""
    problems = []
    for name, text in files.items():
        want = json.loads((UT_DIR / (name + ".meta.json")).read_text())["sha256"]
        if hashlib.sha256(text.encode("utf-8")).hexdigest() != want:
            problems.append(f"{name}: sha256 differs from the recorded extract")
    return problems


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--out", type=Path, help="output directory (default: a new temp directory)")
    ap.add_argument("--check", action="store_true", help="exit 1 unless output equals the recorded extracts")
    args = ap.parse_args(argv)
    out = args.out or Path(tempfile.mkdtemp(prefix="ut_mih_adu_"))
    if out.resolve() == UT_DIR.resolve():
        raise SystemExit("refusing to overwrite the recorded extracts; choose another --out")
    files = build()
    out.mkdir(parents=True, exist_ok=True)
    for name, text in files.items():
        (out / name).write_bytes(text.encode("utf-8"))
    print(f"wrote {len(files)} files to {out}")
    if args.check:
        problems = compare(files)
        for p in problems:
            print("MISMATCH", p, file=sys.stderr)
        if problems:
            return 1
        print("matches the recorded extracts")
    return 0


if __name__ == "__main__":
    sys.exit(main())
