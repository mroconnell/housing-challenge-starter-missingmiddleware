"""Parse Seattle OPCD 2024 ADU Annual Report, Exhibit 10, from the fetched PDF.

Exhibit 10 ("ADU permits on condo parcels by year issued", page 13) carries, per
year issued, AADU / DADU / total units permitted and the share of units on condo
parcels. Both `other_cities.SEATTLE_OPCD` ({year: (aadu, dadu)}) and
`other_cities.SEATTLE_OPCD_CONDO_SHARE` (total "Share of units" column, as printed,
whole percent / 100) come from this one table, so this parser rebuilds both from
the PDF that `scripts/build_other_cities.py --fetch` downloads.

Rows parsed: 2010-2024. The "1994-2009" pooled row and "2025*" (through Q2) row are
skipped, matching the typed dicts.
"""
from __future__ import annotations

import re
import subprocess
from pathlib import Path

PDF_NAME = "OPCD-ADUAnnualReport2024.pdf"
DEFAULT_PDF = (Path(__file__).resolve().parents[2] / "data" / "raw" / "seattle_opcd_adu_report" / PDF_NAME)

_ROW = re.compile(
    r"^\s*(20\d\d)\s+"                        # year (no '*' -> full year only)
    r"([\d,]+)\s+(\d+)\s+(\d+)%\s+"           # AADU units, on condo, share
    r"([\d,]+)\s+(\d+)\s+(\d+)%\s+"           # DADU units, on condo, share
    r"([\d,]+)\s+(\d+)\s+(\d+)%\s*$")         # total units, on condo, share


def _int(s: str) -> int:
    return int(s.replace(",", ""))


def exhibit10_text(pdf: Path = DEFAULT_PDF) -> str:
    """Layout text of the Exhibit 10 block (from its caption to the '*through Q2' note)."""
    txt = subprocess.run(["pdftotext", "-layout", str(pdf), "-"], check=True,
                         capture_output=True, text=True).stdout
    m = re.search(r"Exhibit 10\s+ADU permits on condo parcels by year issued(.*?)\*through Q2", txt, re.S)
    if not m:
        raise ValueError(f"Exhibit 10 table not found in {pdf}")
    return m.group(1)


def parse_exhibit10(pdf: Path = DEFAULT_PDF) -> list[dict]:
    """One dict per full year: aadu, aadu_condo, dadu, dadu_condo, total, total_condo, *_share_pct."""
    rows = []
    for line in exhibit10_text(pdf).splitlines():
        m = _ROW.match(line)
        if not m:
            continue
        g = m.groups()
        r = {"year": int(g[0]),
             "aadu": _int(g[1]), "aadu_condo": int(g[2]), "aadu_share_pct": int(g[3]),
             "dadu": _int(g[4]), "dadu_condo": int(g[5]), "dadu_share_pct": int(g[6]),
             "total": _int(g[7]), "total_condo": int(g[8]), "total_share_pct": int(g[9])}
        if r["aadu"] + r["dadu"] != r["total"] or r["aadu_condo"] + r["dadu_condo"] != r["total_condo"]:
            raise ValueError(f"Exhibit 10 row does not add up: {line!r}")
        rows.append(r)
    if not rows:
        raise ValueError("no Exhibit 10 year rows parsed")
    return rows


def seattle_opcd(pdf: Path = DEFAULT_PDF) -> dict[int, tuple[int, int]]:
    """{year: (aadu_units, dadu_units)}, same shape as other_cities.SEATTLE_OPCD."""
    return {r["year"]: (r["aadu"], r["dadu"]) for r in parse_exhibit10(pdf)}


def seattle_opcd_condo_share(pdf: Path = DEFAULT_PDF, first_year: int = 2019) -> dict[int, float]:
    """{year: printed total 'Share of units' / 100} from `first_year` on, same shape as
    other_cities.SEATTLE_OPCD_CONDO_SHARE (which starts at 2019)."""
    return {r["year"]: round(r["total_share_pct"] / 100, 2)
            for r in parse_exhibit10(pdf) if r["year"] >= first_year}
