"""Licensed fallback copy of the Charlotte 2019 station-area inputs (owner approval 2026-12-11; audit conditions in
audit/noncommercial_licence_check_2026-12-11.md).

The station model (scripts/run_tod_station_model.py) normally reads the counted tables built from Charlotte's live
sources, data/processed/tod_station_area/lots_charlotte_2019.parquet and events_charlotte_2019.parquet. When those are
missing (the live fetch or build failed) or --use-fallback is passed, it reads this de-identified copy instead:

    reference/rehosted/tod_charlotte/   (CC BY-NC-SA 4.0; NOT covered by the repository's Apache-2.0 licence)

The copy holds only the columns the station model reads. Lots are numbered 0..n-1 (`row`) after sorting on the kept
columns (not in the counted table's parcel-number order); there is no parcel id, PIN, address, owner, geometry, coordinate or exact distance.

Rebuild the copy from the counted tables (writes the three files and the .meta.json sidecars with SHA-256):

    uv run --all-extras python -m missing_middleware.tod.charlotte_fallback --build
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

import pandas as pd

from missing_middleware.paths import PROCESSED, REFERENCE

CASE = "charlotte_2019"
DIR = REFERENCE / "rehosted" / "tod_charlotte"
COUNTED = PROCESSED / "tod_station_area"
LOTS = DIR / "lots_charlotte_2019.parquet"
EVENTS = DIR / "events_charlotte_2019.parquet"
HAND_CHECK = DIR / "hand_check_charlotte_2019.csv"
LICENCE = ("CC BY-NC-SA 4.0 (https://creativecommons.org/licenses/by-nc-sa/4.0/legalcode); source: City of Charlotte "
           "and Mecklenburg County GIS; not covered by the repository's Apache-2.0 licence")

# exactly what run_tod_station_model.case_effects / event_windows read
LOT_COLS = ["group", "band", "in_reform_area", "implausible", "acres_land", "homes_existing", "homes_before_win",
            "homes_after_win"]
EVENT_COLS = ["lot_index", "homes", "permit_year"]          # completed_year is empty for Charlotte (permits only)
HAND_COLS = ["lot_index", "window", "class", "homes_recorded", "homes_corrected"]
USED_HAND_CLASSES = ["wrong count", "duplicate"]            # the only classes the station model applies


class FallbackError(RuntimeError):
    pass


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def log_used(reason: str) -> None:
    print(f"[FALLBACK] {CASE}: station-model inputs read from {DIR.relative_to(REFERENCE.parent)}/ ({reason}). "
          f"Licence: {LICENCE}.", file=sys.stderr, flush=True)


def counted_available(src: Path = COUNTED) -> bool:
    return (src / f"lots_{CASE}.parquet").exists() and (src / f"events_{CASE}.parquet").exists()


def build(src: Path = COUNTED, hand_check_csv: Path = REFERENCE / "tod_hand_check_corrections.csv") -> dict:
    """Derive the de-identified copy from the counted tables. Returns {file name: sha256}."""
    L = pd.read_parquet(src / f"lots_{CASE}.parquet", columns=LOT_COLS)
    E = pd.read_parquet(src / f"events_{CASE}.parquet")
    if E.completed_year.notna().any():
        raise FallbackError("Charlotte events now carry completion years; extend EVENT_COLS before rebuilding")
    # The counted table is in parcel-number order, so rows are re-sorted on the kept columns (not on any id) before
    # numbering: a row number then says nothing about which parcel it is.
    L = L.sort_values(["group", "band", "in_reform_area", "acres_land", "homes_existing", "homes_before_win",
                       "homes_after_win"], kind="stable")
    row = pd.Series(range(len(L)), index=L.index)          # counted table's own lot index -> row number
    lots = L.reset_index(drop=True).rename_axis("row")
    for c in ("group", "band"):
        lots[c] = lots[c].astype(str)
    events = E[EVENT_COLS].assign(lot_index=E.lot_index.map(row))
    if events.lot_index.isna().any():
        raise FallbackError("event on a lot missing from the lot table")
    events["lot_index"] = events.lot_index.astype("int64")
    events = events.sort_values(["lot_index", "permit_year", "homes"], kind="stable").reset_index(drop=True)
    H = pd.read_csv(hand_check_csv)
    H = H[(H["case"] == CASE) & H["class"].isin(USED_HAND_CLASSES) & H.lot_index.isin(row.index)]
    H = H.assign(lot_index=H.lot_index.map(row).astype("int64"))[HAND_COLS]

    DIR.mkdir(parents=True, exist_ok=True)
    lots.to_parquet(LOTS, compression="zstd")
    events.to_parquet(EVENTS, compression="zstd", index=False)
    H.to_csv(HAND_CHECK, index=False)
    out = {}
    for f, what in ((LOTS, "one row per lot within 1 mile of a kept stop"), (EVENTS, "one row per new-home permit "
                    "placed on a lot, 2000 on"), (HAND_CHECK, "hand-check corrections the model applies, on fallback row numbers")):
        out[f.name] = sha256(f)
        meta = {"title": f"Charlotte 2019 TOD station-area inputs, de-identified ({f.name})", "contents": what,
                "rows": int({LOTS: len(lots), EVENTS: len(events), HAND_CHECK: len(H)}[f]),
                "licence": "CC BY-NC-SA 4.0", "licence_url": "https://creativecommons.org/licenses/by-nc-sa/4.0/legalcode",
                "credit": "City of Charlotte and Mecklenburg County GIS (see README.md in this folder)",
                "apache_note": "Not covered by the repository's Apache-2.0 licence",
                "derived_from": f"data/processed/tod_station_area/{'lots' if f is LOTS else 'events'}_{CASE}.parquet"
                                if f is not HAND_CHECK else "reference/tod_hand_check_corrections.csv",
                "rehost_basis": "Owner approval 2026-12-11, under the audit's conditions "
                                "(audit/noncommercial_licence_check_2026-12-11.md)",
                "sha256": out[f.name]}
        (DIR / f"{f.name}.meta.json").write_text(json.dumps(meta, indent=2) + "\n")
    return out


def load(verify: bool = True) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """(lots indexed by row, events with lot_index = row and completed_year empty, hand-check rows on row numbers)."""
    for f in (LOTS, EVENTS, HAND_CHECK):
        if not f.exists():
            raise FallbackError(f"fallback file missing: {f}")
        if verify:
            want = json.loads((DIR / f"{f.name}.meta.json").read_text())["sha256"]
            if sha256(f) != want:
                raise FallbackError(f"{f.name}: SHA-256 does not match {f.name}.meta.json")
    L = pd.read_parquet(LOTS)
    E = pd.read_parquet(EVENTS).assign(completed_year=float("nan"), preferred="permit")
    H = pd.read_csv(HAND_CHECK).assign(case=CASE)
    return L, E, H


if __name__ == "__main__":
    if "--build" in sys.argv[1:]:
        for name, h in build().items():
            print(f"{name}  {h}")
    else:
        print(__doc__)
