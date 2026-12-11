"""Oregon DLCD HB 4006 annual summaries: fetch the PDFs and count ADUs permitted.

Reproduces the typed series `OR_panel32_exPortland` in statewide_states.SERIES from the
published PDFs, so the ADU model does not rest on hand-typed numbers.

Source: Oregon DLCD "Permitted and produced housing reporting (HB 4006) annual summary",
one PDF per year, served by the Oregon State Library digital collections
(robots.txt allows /assets/displaypdf/).

Parsing uses poppler's `pdftotext -tsv` (word boxes), not `-layout` text. The tables leave
empty cells blank, so splitting a layout line on whitespace shifts later columns left
(the older `madison_like.dlcd_adu_permitted` refuses such rows). Here each number is put in
the column whose header it sits under: numbers are right-aligned, and their right edge
lines up with the right edge of the column's header word ("ADU", "Duplex", "Home", ...).

Rules (applied the same way every year):
- Only the "Permitted" half of the first table is read: the leftmost "ADU" header on a page
  is the permitted ADU column; the second is "Produced". A city's first row in the document
  belongs to the first table (all units); later tables repeat the city names.
- A city row with numbers but a blank ADU cell counts as 0 ADUs permitted
  (status "blank_cell_as_zero"). A city row with no numbers at all is "not_reported".
- Each row is checked: SF total = SF detached + SF attached + duplex + ADU + manufactured,
  with blank cells as 0. The check result is reported, not enforced.
- The year comes from the PDF itself: "Year: 20xx" in the text, else the leading year of
  the PDF title (pdfinfo).
"""
from __future__ import annotations

import csv
import datetime as dt
import hashlib
import io
import json
import re
import subprocess
import urllib.request
from pathlib import Path

from missing_middleware.comparison.statewide_states import SERIES

IDS = ("167053", "167059", "167065", "167071", "167078", "274745")
URL_TEMPLATE = "https://digitalcollections.library.oregon.gov/assets/displaypdf/{id}"
UA = "missing-middleware-research/1.0 (public data)"
SERIES_KEY = "OR_panel32_exPortland"
PANEL_CITIES: tuple[str, ...] = tuple(SERIES[SERIES_KEY]["denominator"][1][1])
PANEL_YEARS = (2018, 2019, 2020, 2021, 2022)  # the years every one of the 32 cities reported

# Permitted-side columns, keyed by the last word of their header (the word whose right
# edge the right-aligned numbers line up with).
_COLS = {"Units": "total", "Total": "sf_total", "Detached": "sf_detached", "Attached": "sf_attached",
         "Duplex": "duplex", "ADU": "adu", "Home": "manuf"}
_TOL = 6.0  # points; a number's right edge must sit this close to its header's right edge


def pdf_name(id_: str) -> str:
    return f"hb4006_{id_}.pdf"


# ---------------------------------------------------------------------------
# Download
# ---------------------------------------------------------------------------

def _get(url: str, timeout: int = 300) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def _record(folder: Path, name: str, url: str) -> None:
    """Add url, accessed date, bytes and sha256 for `name` to folder/_downloads.json.
    Accepts both manifest shapes used in the repo: a dict keyed by file name (other_cities._record)
    or a list of {"file": ...} entries (the existing data/raw/statewide_states/or manifest)."""
    p = folder / name
    entry = {"url": url, "accessed": dt.date.today().isoformat(), "bytes": p.stat().st_size,
             "sha256": hashlib.sha256(p.read_bytes()).hexdigest()}
    man_path = folder / "_downloads.json"
    man = json.loads(man_path.read_text()) if man_path.exists() else {}
    if isinstance(man, list):
        man = [e for e in man if e.get("file") != name] + [{"file": name, **entry}]
        man.sort(key=lambda e: e.get("file", ""))
    else:
        man[name] = entry
    man_path.write_text(json.dumps(man, indent=2, sort_keys=True))


def fetch(raw_dir: Path) -> list[Path]:
    """Download all six summaries into raw_dir and record them in raw_dir/_downloads.json."""
    raw_dir = Path(raw_dir)
    raw_dir.mkdir(parents=True, exist_ok=True)
    out = []
    for id_ in IDS:
        url = URL_TEMPLATE.format(id=id_)
        data = _get(url)
        if not data.startswith(b"%PDF"):
            raise ValueError(f"{url} did not return a PDF")
        path = raw_dir / pdf_name(id_)
        path.write_bytes(data)
        _record(raw_dir, path.name, url)
        out.append(path)
    return out


# ---------------------------------------------------------------------------
# Parse
# ---------------------------------------------------------------------------

def pdf_year(pdf: Path) -> int:
    txt = subprocess.run(["pdftotext", "-layout", str(pdf), "-"], capture_output=True, text=True,
                         check=True).stdout
    m = re.search(r"Year:\s*(20\d\d)", txt)
    if m:
        return int(m.group(1))
    info = subprocess.run(["pdfinfo", str(pdf)], capture_output=True, text=True, check=True).stdout
    m = re.search(r"^Title:\s*(20\d\d)\b", info, re.M)
    if m:
        return int(m.group(1))
    raise ValueError(f"no year found in {pdf}")


def _words(pdf: Path) -> list[dict]:
    out = subprocess.run(["pdftotext", "-tsv", str(pdf), "-"], capture_output=True, text=True,
                         check=True).stdout
    words = []
    for r in csv.DictReader(io.StringIO(out), delimiter="\t"):
        if r["level"] != "5" or not r["text"].strip():
            continue
        left, width = float(r["left"]), float(r["width"])
        words.append(dict(page=int(r["page_num"]), left=left, right=left + width,
                          top=float(r["top"]), text=r["text"]))
    return words


def _header(page_words: list[dict]) -> dict[str, float] | None:
    """Right edges of the permitted-side column headers on one page, or None if no header."""
    adus = sorted((w for w in page_words if w["text"] == "ADU"), key=lambda w: w["left"])
    if not adus:
        return None
    adu = adus[0]
    line = sorted((w for w in page_words if abs(w["top"] - adu["top"]) < 4 and w["left"] < adu["left"] + 80),
                  key=lambda w: w["left"])
    det = next(w for w in line if w["text"] == "Detached")
    sf_total = max((w for w in line if w["text"] == "Total" and w["right"] < det["left"]), key=lambda w: w["right"])
    # Total residential units: header ends "Units" (2021+) or "Permitted" (2018-2020 layout).
    cols = {"total": max(w["right"] for w in line if w["text"] != "City" and w["right"] < sf_total["left"]),
            "sf_total": sf_total["right"]}
    for w in line:
        key = _COLS.get(w["text"])
        if key and key not in ("total", "sf_total"):
            cols.setdefault(key, w["right"])
    cols["_city_max_left"] = min(w["left"] for w in line if w["text"] != "City")
    cols["_top"] = adu["top"]
    return cols


def parse_pdf(pdf: Path, cities: tuple[str, ...] = PANEL_CITIES) -> list[dict]:
    """One row per city: first-table permitted values and an ADU status."""
    words = _words(pdf)
    pages = sorted({w["page"] for w in words})
    by_page = {p: [w for w in words if w["page"] == p] for p in pages}
    headers, last = {}, None
    for p in pages:
        h = _header(by_page[p])
        headers[p] = h or last
        last = headers[p]

    # Rows in document order: (page, top) groups.
    found: dict[str, dict] = {}
    for p in pages:
        h = headers[p]
        if h is None:
            continue
        ws = [w for w in by_page[p] if w["top"] > h["_top"] + 5]
        lines: list[list[dict]] = []
        for w in sorted(ws, key=lambda w: (w["top"], w["left"])):
            if lines and abs(lines[-1][0]["top"] - w["top"]) < 3:
                lines[-1].append(w)
            else:
                lines.append([w])
        for ln in lines:
            name = " ".join(w["text"] for w in ln if w["left"] < h["_city_max_left"]
                            and not re.fullmatch(r"-?\d+", w["text"]))
            if name not in cities or name in found:
                continue
            nums = [w for w in ln if re.fullmatch(r"-?\d+", w["text"]) and w["left"] >= h["_city_max_left"] - 30]
            vals: dict[str, int] = {}
            stray = []
            col_edges = {k: v for k, v in h.items() if not k.startswith("_")}
            for w in nums:
                k, edge = min(col_edges.items(), key=lambda kv: abs(kv[1] - w["right"]))
                if abs(edge - w["right"]) <= _TOL:
                    if k in vals:
                        stray.append(w["text"])
                    vals[k] = int(w["text"])
                # numbers right of the permitted half (MF / produced) match no column within tolerance
                elif w["right"] < col_edges["manuf"] + _TOL:
                    stray.append(w["text"])
            if not nums:
                status, adu = "not_reported", None
            elif "adu" in vals:
                status, adu = "observed", vals["adu"]
            else:
                status, adu = "blank_cell_as_zero", 0
            parts = [vals.get(k, 0) for k in ("sf_detached", "sf_attached", "duplex", "adu", "manuf")]
            check = ("no_sf_total" if "sf_total" not in vals else
                     "sf_total_check_ok" if vals["sf_total"] == sum(parts) else "sf_total_check_failed")
            found[name] = dict(city=name, adu_permitted=adu, status=status, check=check,
                               stray_numbers=" ".join(stray), page=p, **{k: vals.get(k) for k in _COLS.values()})
    for c in cities:
        found.setdefault(c, dict(city=c, adu_permitted=None, status="city_not_listed", check="",
                                 stray_numbers="", page=None, **{k: None for k in _COLS.values()}))
    return [found[c] for c in cities]


def city_rows(raw_dir: Path, cities: tuple[str, ...] = PANEL_CITIES) -> list[dict]:
    """Per-city, per-year rows from every summary PDF found in raw_dir."""
    rows = []
    for id_ in IDS:
        pdf = Path(raw_dir) / pdf_name(id_)
        if not pdf.exists():
            continue
        yr = pdf_year(pdf)
        for r in parse_pdf(pdf, cities):
            rows.append(dict(year=yr, source_id=id_, **r))
    return rows


def counts(raw_dir: Path, years: tuple[int, ...] = PANEL_YEARS,
           return_rows: bool = False) -> dict[int, int] | tuple[dict[int, int], list[dict]]:
    """Sum of ADUs permitted over the 32 panel cities, by year (default 2018-2022).
    A city not reported in a year adds nothing (the panel was chosen so that all 32 report)."""
    rows = city_rows(raw_dir)
    out = {y: sum(r["adu_permitted"] or 0 for r in rows if r["year"] == y) for y in years}
    return (out, rows) if return_rows else out
