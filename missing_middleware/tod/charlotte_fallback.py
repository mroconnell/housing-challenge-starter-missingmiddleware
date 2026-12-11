"""Licensed fallback copy of the Charlotte 2019 station-area inputs (owner approval 2026-12-11; audit conditions in
audit/noncommercial_licence_check_2026-12-11.md).

The station model (scripts/run_tod_station_model.py) normally reads the counted tables built from Charlotte's live
sources, data/processed/tod_station_area/lots_charlotte_2019.parquet and events_charlotte_2019.parquet. When those are
missing (the live fetch or build failed) or --use-fallback is passed, it reads this de-identified copy instead:

    reference/rehosted/tod_charlotte/   (CC BY-NC-SA 4.0; NOT covered by the repository's Apache-2.0 licence)

The copy holds only the columns the station model reads. Lots are numbered 0..n-1 (`row`) after sorting on the kept
columns (not in the counted table's parcel-number order); there is no parcel id, PIN, address, owner, geometry, coordinate or exact distance.

Big-lot check: the copy carries the scripted check's lot input, `r1_not_homes` (R1 of
missing_middleware/tod/big_lot_check.py, from the lot's land use and the cited code list; the land use itself is not
kept), so the station model runs R1-R4 on the copy exactly as on the counted tables (R2 and R4 do not run for
Charlotte on either: permits only, and no property-file unit count). The AI-helper hand-check rows are not in the copy.

Every use of the copy (and every live failure) prints a [FALLBACK] line and writes a dated row to the fetch status file
(missing_middleware/fetch_status.py, reference/fetch_status.csv).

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
COPY_DATE = "2026-12-11"   # date the copy was last rebuilt from the counted tables (README.md, .meta.json)
LICENCE = ("CC BY-NC-SA 4.0 (https://creativecommons.org/licenses/by-nc-sa/4.0/legalcode); source: City of Charlotte "
           "and Mecklenburg County GIS; not covered by the repository's Apache-2.0 licence")

# exactly what run_tod_station_model.case_effects / event_windows read, plus the big-lot check's lot input
LOT_COLS = ["group", "band", "in_reform_area", "implausible", "acres_land", "homes_existing", "homes_before_win",
            "homes_after_win"]
CHECK_COLS = ["r1_not_homes"]
EVENT_COLS = ["lot_index", "homes", "permit_year"]          # completed_year is empty for Charlotte (permits only)


class FallbackError(RuntimeError):
    pass


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def log_used(reason: str, used_by: str = "scripts/run_tod_station_model.py") -> None:
    """[FALLBACK] line on screen and a dated 'saved copy' row in the fetch status file."""
    from missing_middleware import fetch_status as FS
    print(f"[FALLBACK] {CASE}: station-model inputs read from {DIR.relative_to(REFERENCE.parent)}/ ({reason}). "
          f"Licence: {LICENCE}.", file=sys.stderr, flush=True)
    FS.record("tod", "Charlotte", "Charlotte 2019 station-area inputs", used_by, "saved copy", reason=reason,
              copy_date=COPY_DATE)


def log_live_failed(used_by: str, e: BaseException, consequence: str, status: str = "saved copy") -> None:
    """[FALLBACK] line and a dated fetch-status row when a live Charlotte fetch or build fails. consequence says what
    happens next; status is "saved copy" (the station model will read the copy) or "left out" (the consumer cannot use
    the copy and runs or stops without Charlotte)."""
    from missing_middleware import fetch_status as FS
    print(f"[FALLBACK] {CASE} live fetch or build failed in {used_by} ({type(e).__name__}: {e}). {consequence} "
          f"Licence of the copy: {LICENCE}.", file=sys.stderr, flush=True)
    FS.record("tod", "Charlotte", "Charlotte 2019 live sources", used_by, status,
              reason=f"live failed ({type(e).__name__}); {consequence}", copy_date=COPY_DATE if status == "saved copy" else "")


def counted_available(src: Path = COUNTED) -> bool:
    return (src / f"lots_{CASE}.parquet").exists() and (src / f"events_{CASE}.parquet").exists()


def build(src: Path = COUNTED) -> dict:
    """Derive the de-identified copy from the counted tables and the scripted big-lot check's R1 flag (computed from
    the counted lot table's land use and the cited code list). Returns {file name: sha256}."""
    from missing_middleware.tod import big_lot_check as BL
    L = pd.read_parquet(src / f"lots_{CASE}.parquet", columns=LOT_COLS)
    tr = BL.case_traits(CASE, src, need_units=False)
    flag = tr.get("r1_not_homes")
    L["r1_not_homes"] = flag.reindex(L.index).fillna(False).astype(bool) if flag is not None else False
    E = pd.read_parquet(src / f"events_{CASE}.parquet")
    if E.completed_year.notna().any():
        raise FallbackError("Charlotte events now carry completion years; extend EVENT_COLS before rebuilding")
    # The counted table is in parcel-number order, so rows are re-sorted on the kept columns (not on any id) before
    # numbering: a row number then says nothing about which parcel it is.
    L = L.sort_values(["group", "band", "in_reform_area", "acres_land", "homes_existing", "homes_before_win",
                       "homes_after_win", "r1_not_homes"], kind="stable")
    row = pd.Series(range(len(L)), index=L.index)          # counted table's own lot index -> row number
    lots = L.reset_index(drop=True).rename_axis("row")
    for c in ("group", "band"):
        lots[c] = lots[c].astype(str)
    events = E[EVENT_COLS].assign(lot_index=E.lot_index.map(row))
    if events.lot_index.isna().any():
        raise FallbackError("event on a lot missing from the lot table")
    events["lot_index"] = events.lot_index.astype("int64")
    events = events.sort_values(["lot_index", "permit_year", "homes"], kind="stable").reset_index(drop=True)

    DIR.mkdir(parents=True, exist_ok=True)
    lots.to_parquet(LOTS, compression="zstd")
    events.to_parquet(EVENTS, compression="zstd", index=False)
    out = {}
    for f, what in ((LOTS, "one row per lot within 1 mile of a kept stop, with the big-lot check's R1 flag"),
                    (EVENTS, "one row per new-home permit placed on a lot, 2000 on")):
        out[f.name] = sha256(f)
        meta = {"title": f"Charlotte 2019 TOD station-area inputs, de-identified ({f.name})", "contents": what,
                "rows": int({LOTS: len(lots), EVENTS: len(events)}[f]),
                "built": COPY_DATE,
                "licence": "CC BY-NC-SA 4.0", "licence_url": "https://creativecommons.org/licenses/by-nc-sa/4.0/legalcode",
                "credit": "City of Charlotte and Mecklenburg County GIS (see README.md in this folder)",
                "apache_note": "Not covered by the repository's Apache-2.0 licence",
                "derived_from": f"data/processed/tod_station_area/{'lots' if f is LOTS else 'events'}_{CASE}.parquet"
                                + (" and reference/tod_r1_not_homes_codes.csv (r1_not_homes)" if f is LOTS else ""),
                "rehost_basis": "Owner approval 2026-12-11, under the audit's conditions "
                                "(audit/noncommercial_licence_check_2026-12-11.md)",
                "sha256": out[f.name]}
        (DIR / f"{f.name}.meta.json").write_text(json.dumps(meta, indent=2) + "\n")
    return out


def load(verify: bool = True) -> tuple[pd.DataFrame, pd.DataFrame, dict]:
    """(lots indexed by row with LOT_COLS, events with lot_index = row and completed_year empty, big-lot check traits
    for run_tod_station_model.event_windows)."""
    from missing_middleware.tod import big_lot_check as BL
    for f in (LOTS, EVENTS):
        if not f.exists():
            raise FallbackError(f"fallback file missing: {f}")
        if verify:
            want = json.loads((DIR / f"{f.name}.meta.json").read_text())["sha256"]
            if sha256(f) != want:
                raise FallbackError(f"{f.name}: SHA-256 does not match {f.name}.meta.json")
    L = pd.read_parquet(LOTS)
    E = pd.read_parquet(EVENTS).assign(completed_year=float("nan"), preferred="permit")
    place = BL.place_of(CASE)
    traits = {"place": place, "fallback": True}
    if BL.r1_values(place) is not None:            # R1 runs on the copy exactly where it runs on the counted table
        traits["r1_not_homes"] = L["r1_not_homes"].astype(bool)
    return L[LOT_COLS], E, traits


if __name__ == "__main__":
    if "--build" in sys.argv[1:]:
        for name, h in build().items():
            print(f"{name}  {h}")
    else:
        print(__doc__)
