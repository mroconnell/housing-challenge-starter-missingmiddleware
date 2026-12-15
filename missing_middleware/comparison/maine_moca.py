"""Read Maine's 2025 ADU count straight from the MOCA report PDF (no typed constant to drift).

Source: Maine Office of Community Affairs, "2025 Statewide Housing Data Collection Results Summary (FINAL)",
https://mobile.maine.gov/moca/sites/maine.gov.moca/files/2025%20Statewide%20Housing%20Data%20Collection%20Results%20Summary%20FINAL.pdf
Fetched by script (me_ut_fetch.fetch_maine) into data/raw/statewide_states/me/; only its checksum is committed, in
reference/source_checksums/me/ (the stop-gap rehost was removed 2026-12-11: Maine's terms don't allow republishing). Text is extracted with poppler's
pdftotext (a system tool, not a Python dependency).
"""
from __future__ import annotations

import hashlib
import json
import re
import shutil
import subprocess
from pathlib import Path

_ROOT = Path(__file__).resolve().parents[2]
FETCHED_PDF = _ROOT / "data" / "raw" / "statewide_states" / "me" / "me_2025_housing_data_summary.pdf"
CHECKSUM_DIR = _ROOT / "reference" / "source_checksums" / "me"


def check_sha256(pdf: Path = FETCHED_PDF) -> str:
    meta = json.loads((CHECKSUM_DIR / (pdf.name + ".meta.json")).read_text())
    got = hashlib.sha256(pdf.read_bytes()).hexdigest()
    if got != meta["sha256"]:
        raise ValueError(f"{pdf.name}: sha256 {got} does not match recorded {meta['sha256']}")
    return got


def read_2025(pdf: Path = FETCHED_PDF) -> dict:
    """ADUs permitted in 2025 by the statewide survey, the number of reporting municipalities, and their share
    of Maine's population, parsed from the report's tables."""
    check_sha256(pdf)
    if shutil.which("pdftotext") is None:
        raise RuntimeError("pdftotext (poppler) is needed to read the Maine report")
    text = subprocess.run(["pdftotext", "-layout", str(pdf), "-"], capture_output=True, text=True, check=True).stdout
    m = re.search(r"Statewide Survey \((\d+) jurisdictions\)\s*\n\s*Permitted housing units\s+([\d,]+)", text)
    if not m:
        raise ValueError("Maine report: statewide-survey permitted-units row not found")
    share = re.search(r"Statewide housing survey\s+(\d+)\s+\d+%\s+[\d,]+\s+([\d.]+)%", text)
    if not share:
        raise ValueError("Maine report: statewide-survey population share not found")
    return dict(municipalities=int(m.group(1)), adus=int(m.group(2).replace(",", "")),
                population_share=round(float(share.group(2)) / 100, 3))
