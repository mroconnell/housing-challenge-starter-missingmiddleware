"""Build the tool's Data credits page data from reference/data_credits.csv.

In:  reference/data_credits.csv (team-made: one row per outside dataset in docs/DATA_PROVENANCE.md, with how the tool
     uses it, its licence and any credit lines its licence asks for, several split by " | ")
     docs/DATA_PROVENANCE.md (the full dataset inventory; checked, not changed)
Out: ui/public/credits.json

How each source is used (owner 2026-12-10; refreshed 2026-12-15 from the code paths that build the bundles):
- model: the data feed a main number the tool shows (a reform's Summary, Where map or main line and range).
- sensitivity: the data feed only a side case or check the tool shows (a labelled case on How sure, or the ADU
  Where tab's causal forest view), never the main numbers.
- development: used to test, check or calibrate the model during development; no number the tool shows depends on
  it (the contest organizers' option 3 for manually collected data). Checks shown only on unfinished ("coming soon")
  tabs count here.
- dropped: no longer fetched or used (owner ruling, terms, or a cut); kept so the record stays complete.
- read: documents, reports and laws the team read and cites.

Which use each row has is checked against the code in tests/test_data_credits.py.

Checks: every outside dataset row of the provenance inventory (team-created rows excepted) is matched by exactly one
credits row, by the start of its dataset name, and every credits row (except "extra:" rows) matches one inventory row.
So a new source added to the provenance file fails the build until it is given a credits row.

    python scripts/build_credits.py           # write ui/public/credits.json
    python scripts/build_credits.py --check   # fail if the JSON is out of date
"""
from __future__ import annotations

import csv
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CSV = ROOT / "reference" / "data_credits.csv"
PROV = ROOT / "docs" / "DATA_PROVENANCE.md"
OUT = ROOT / "ui" / "public" / "credits.json"

USES = ("model", "sensitivity", "development", "dropped", "read")
REFORMS = {"all", "baseline", "adu", "middle", "tod", "parking"}
FIELDS = ["key", "publisher", "used_for", "use", "reforms", "licence", "url", "credit"]


def plain(s: str) -> str:
    """Markdown cell to plain text: links to their label, no backticks or bold."""
    return re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", s).replace("`", "").replace("**", "").strip()


def provenance_rows() -> list[dict]:
    """The outside datasets in the main inventory table (team-created rows left out)."""
    rows = []
    for line in PROV.read_text(encoding="utf-8").splitlines():
        if line.startswith("## Parking pre-repeal"):
            break
        if not line.startswith("| ") or line.startswith("| Dataset") or line.startswith("| ---"):
            continue
        c = [x.strip() for x in line.strip().strip("|").split(" | ")]
        if c[-1].startswith("Team-created") or c[1].startswith("Team-") or "Team-derived" in c[1]:
            continue
        rows.append({"dataset": plain(c[0]), "source": c[1]})
    return rows


def load() -> list[dict]:
    with CSV.open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    problems = []
    if not rows or list(rows[0]) != FIELDS:
        problems.append(f"{CSV.name}: columns must be {FIELDS}")
    keys = [r["key"] for r in rows]
    if len(set(keys)) != len(keys):
        problems.append("duplicate keys")
    for r in rows:
        if r["use"] not in USES:
            problems.append(f"{r['key']}: use {r['use']!r} not in {USES}")
        if not set(r["reforms"].split(";")) <= REFORMS:
            problems.append(f"{r['key']}: reforms {r['reforms']!r}")
        if not (r["publisher"] and r["used_for"] and r["licence"]):
            problems.append(f"{r['key']}: publisher, used_for and licence are required")
        if r["url"] and not r["url"].startswith("https://"):
            problems.append(f"{r['key']}: url must start with https://")
        if re.search(r"CC BY|Open Government Licence", r["licence"]) and "(not used)" not in r["licence"] and not r["credit"]:
            problems.append(f"{r['key']}: licence {r['licence']!r} asks for a credit line")
    prov = provenance_rows()
    real = [r for r in rows if not r["key"].startswith("extra:")]
    for p in prov:
        hits = [r["key"] for r in real if p["dataset"].startswith(r["key"])]
        if len(hits) != 1:
            problems.append(f"provenance row {p['dataset'][:70]!r}: {len(hits)} credits rows match (need 1)")
    for r in real:
        if not any(p["dataset"].startswith(r["key"]) for p in prov):
            problems.append(f"credits row {r['key']!r} matches no provenance row")
    if problems:
        raise SystemExit("data credits check failed:\n  " + "\n  ".join(problems))
    return rows


def build(rows: list[dict]) -> dict:
    lines = lambda r: [x.strip() for x in r["credit"].split(" | ") if x.strip()]  # noqa: E731
    items = [{"publisher": r["publisher"], "used_for": r["used_for"], "use": r["use"], "reforms": r["reforms"].split(";"),
              "licence": r["licence"], "url": r["url"] or None, "credit": lines(r)} for r in rows]
    credits = sorted({x for r in rows for x in lines(r)})
    return {"source": "reference/data_credits.csv", "provenance": "docs/DATA_PROVENANCE.md",
            "counts": {u: sum(1 for r in rows if r["use"] == u) for u in USES},
            "credit_lines": credits, "items": items}


def main() -> None:
    data = build(load())
    text = json.dumps(data, ensure_ascii=False, indent=1) + "\n"
    if "--check" in sys.argv:
        if not OUT.exists() or OUT.read_text(encoding="utf-8") != text:
            raise SystemExit(f"{OUT.relative_to(ROOT)} is out of date: run python scripts/build_credits.py")
        print("credits.json is current")
        return
    OUT.write_text(text, encoding="utf-8")
    c = data["counts"]
    print(f"wrote {OUT.relative_to(ROOT)}: " + ", ".join(f"{c[u]} {u}" for u in USES)
          + f"; {len(data['credit_lines'])} credit lines")


if __name__ == "__main__":
    main()
