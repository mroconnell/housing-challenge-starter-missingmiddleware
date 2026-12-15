"""Rhode Island Executive Office of Housing (EOH) annual ADU reports: fetch and parse.

Replaces the typed Rhode Island numbers with values read from the downloaded reports:
- `counts`: statewide ADUs permitted by calendar year, from Attachment 3 ("ADU Reports Over Time", row
  "Units Permitted"). The 2026 report (4th annual) gives 2021-2025: 62, 53, 71, 163, 262 = SERIES["RI_statewide"].
- `town_table` / `reporting_towns`: Attachment 1, ADUs permitted by town for the report's two years. A town that
  did not report is blank (2025 report) or "*" (2026 report).
- `reporting_shares`: share of Rhode Island's one-unit detached homes (ACS 2020-2024 B25024_002) in the towns that
  reported = COVERAGE["RI_statewide"] in pooled_regression.py (2023-2024: 33 of 39 towns -> 0.8704; 2025: 32 of
  39 -> 0.8099). Each year uses the earliest report that covers it, because Attachment 3 of the 2026 report keeps
  the 2024 total from the 2025 report (163), not its own updated 2024 column (149, 32 towns).
  Towns are county subdivisions (060), matched by name to the 2024 Gazetteer county subdivision file.

Download is network-only (not used by tests). Text comes from `pdftotext -layout` (poppler).
"""
from __future__ import annotations

import re
import subprocess
import zipfile
from pathlib import Path

from missing_middleware.comparison.other_cities import _record

URLS = {
    # 4th annual report (2026): Attachment 1 = 2024 and 2025; Attachment 3 = 2021-2025.
    "ri_eoh_adu_report_2026.pdf": "https://housing.ri.gov/media/3571/download",
    # 3rd annual report (2025): Attachment 1 = 2023 and 2024; Attachment 3 = 2021-2024.
    "ri_eoh_adu_report_2025.pdf":
        "https://housing.ri.gov/sites/g/files/xkgbur401/files/2025-02/ADU%20Report%202025.pdf",
}
UA = "missing-middleware-research/1.0 (public data)"
N_TOWNS = 39


def fetch(raw_dir: Path, log=print) -> list[Path]:
    """Download both reports into raw_dir (own User-Agent, so not other_cities._get) and record url, accessed date, bytes and sha256 in _downloads.json."""
    import urllib.request
    raw_dir.mkdir(parents=True, exist_ok=True)
    out = []
    for name, url in URLS.items():
        log(f"fetching {url}")
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=300) as r:
            body = r.read()
        if not body.startswith(b"%PDF"):
            raise ValueError(f"{url} did not return a PDF")
        (raw_dir / name).write_bytes(body)
        _record(raw_dir, name, url, {"publisher": "Rhode Island Executive Office of Housing",
                                     "user_agent": UA})
        out.append(raw_dir / name)
    return out


def pdf_text(pdf: Path) -> str:
    return subprocess.run(["pdftotext", "-layout", str(pdf), "-"], capture_output=True, text=True,
                          check=True).stdout


def _section(text: str, n: int) -> str:
    """Text of Attachment n (from its heading line to the next attachment heading)."""
    lines = text.splitlines()
    starts = [i for i, ln in enumerate(lines) if re.fullmatch(r"\s*Attachment \d\s*", ln)]
    for k, i in enumerate(starts):
        if lines[i].strip() == f"Attachment {n}":
            end = starts[k + 1] if k + 1 < len(starts) else len(lines)
            return "\n".join(lines[i:end])
    raise ValueError(f"Attachment {n} not found")


def counts(pdf: Path) -> dict[int, int]:
    """Statewide ADUs permitted by calendar year, Attachment 3 row 'Units Permitted'."""
    sec = _section(pdf_text(pdf), 3)
    years = None
    for ln in sec.splitlines():
        if re.fullmatch(r"\s*(20\d\d\s+)+20\d\d\s*", ln):
            years = [int(y) for y in ln.split()]
        m = re.match(r"\s*Units Permitted\s+([\d\s]+)$", ln)
        if m and years:
            vals = [int(v) for v in m.group(1).split()]
            if len(vals) != len(years):
                raise ValueError(f"Attachment 3: {len(years)} years but {len(vals)} values")
            return dict(zip(years, vals))
    raise ValueError("Attachment 3 'Units Permitted' row not found")


def town_table(pdf: Path) -> tuple[list[int], dict[str, list[int | None]], list[int]]:
    """Attachment 1: (years, {town: [permitted y1, permitted y2, CO y1, CO y2]}, published Total row).
    None = the town did not report (blank or '*'). Raises if a row is ambiguous or the town sums miss the Total."""
    sec = _section(pdf_text(pdf), 1)
    m = re.search(r"Certificates of Occupancy in (\d{4}) and (\d{4})", sec)
    if not m:
        raise ValueError("Attachment 1 title (years) not found")
    years = [int(m.group(1)), int(m.group(2))]
    rows: dict[str, list[int | None]] = {}
    total = None
    for ln in sec.splitlines():
        r = re.match(r"\s*([A-Z][A-Za-z.]*(?: [A-Z][A-Za-z.]*)*)((?:\s+(?:\d+|\*))*)\s*$", ln)
        if not r:
            continue
        name, toks = r.group(1), r.group(2).split()
        if name in ("Municipality", "Attachment"):
            continue
        if name == "Total":
            total = [int(t) for t in toks]
            break
        if len(toks) == 0:
            rows[name] = [None] * 4
        elif len(toks) == 4:
            rows[name] = [None if t == "*" else int(t) for t in toks]
        else:
            raise ValueError(f"Attachment 1: ambiguous row {ln!r}")
    if total is None or len(total) != 4:
        raise ValueError("Attachment 1 Total row not found")
    if len(rows) != N_TOWNS:
        raise ValueError(f"Attachment 1: {len(rows)} towns, expected {N_TOWNS}")
    for j in range(4):
        s = sum(v[j] for v in rows.values() if v[j] is not None)
        if s != total[j]:
            raise ValueError(f"Attachment 1 column {j}: towns sum {s} != Total {total[j]}")
    return years, rows, total


def reporting_towns(pdf: Path) -> dict[int, list[str]]:
    """Towns that gave an ADUs-permitted number, for each of the report's two Attachment 1 years."""
    years, rows, _ = town_table(pdf)
    return {y: sorted(t for t, v in rows.items() if v[j] is not None) for j, y in enumerate(years)}


def series_reporting_towns(pdfs: list[Path]) -> dict[int, list[str]]:
    """Reporting towns by year across several reports; each year from the earliest report covering it
    (matches Attachment 3, which keeps each year's total as first published)."""
    out: dict[int, list[str]] = {}
    tables = sorted((town_table(p)[0], p) for p in pdfs)
    for _years, p in tables:
        for y, towns in reporting_towns(p).items():
            out.setdefault(y, towns)
    return dict(sorted(out.items()))


def _town(name: str) -> str:
    return re.sub(r" (town|city)$", "", name.strip())


def town_homes(gazetteer_cousubs_zip: Path, b25024: Path) -> tuple[dict[str, float], float]:
    """One-unit detached homes (B25024_E002) by Rhode Island town (county subdivision, matched by Gazetteer
    name) and for the whole state. b25024 is the ACS table-based summary file (acsdt5y2024-b25024.dat)."""
    z = zipfile.ZipFile(gazetteer_cousubs_zip)
    names: dict[str, str] = {}
    with z.open(z.namelist()[0]) as f:
        header = f.readline().decode("utf-8").rstrip("\r\n").split("\t")
        iu, ig, iname = header.index("USPS"), header.index("GEOID"), header.index("NAME")
        for raw in f:
            p = raw.decode("utf-8").rstrip("\r\n").split("\t")
            if p[iu] == "RI" and p[ig] != "4400500000":  # 'County subdivisions not defined' (water)
                names[p[ig]] = _town(p[iname])
    homes, state = {}, None
    with open(b25024, encoding="utf-8") as f:
        header = f.readline().rstrip("\n").split("|")
        k = header.index("B25024_E002")
        for line in f:
            if line.startswith("0400000US44|"):
                state = float(line.split("|")[k])
            elif line.startswith("0600000US44"):
                p = line.rstrip("\n").split("|")
                gid = p[0][9:]
                if gid in names:
                    homes[names[gid]] = float(p[k])
    if state is None or len(homes) != N_TOWNS:
        raise ValueError(f"Rhode Island homes: state={state}, towns={len(homes)}")
    return homes, state


def reporting_shares(pdfs: list[Path], gazetteer_cousubs_zip: Path, b25024: Path,
                     digits: int = 4) -> dict[int, float]:
    """Share of Rhode Island's one-unit detached homes in the towns that reported, by year (rounded)."""
    homes, state = town_homes(gazetteer_cousubs_zip, b25024)
    out = {}
    for y, towns in series_reporting_towns(pdfs).items():
        missing = [t for t in towns if t not in homes]
        if missing:
            raise ValueError(f"{y}: towns not in the Gazetteer: {missing}")
        out[y] = round(sum(homes[t] for t in towns) / state, digits)
    return out
