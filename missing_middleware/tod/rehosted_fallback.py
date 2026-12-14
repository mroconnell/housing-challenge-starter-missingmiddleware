"""Rehosted fallback copies of the TOD station-area inputs for the places whose source terms allow redistribution
(docs/tod/REHOST_TERMS_CHECK_2026-12-14.md; owner request 2026-12-14 17:52 UTC). Charlotte keeps its own module
(missing_middleware/tod/charlotte_fallback.py, CC BY-NC-SA 4.0); this module does the same job for the other places.

Each place has one folder under reference/rehosted/ with its own LICENSE (the source's own terms, carried over) and a
README with the credit, the source URLs, the date the terms were read and the quotes relied on. The repository's
Apache-2.0 licence does NOT cover these files.

    place folder                      cases                                                   licence carried
    reference/rehosted/tod_denver/    denver_2018                                             CC BY 3.0
    reference/rehosted/tod_portland/  portland_2020                                           ODC PDDL 1.0
    reference/rehosted/tod_saltlake/  slc_2010                                                CC BY 4.0
    reference/rehosted/tod_austin/    austin_2009 (city land-use swap)                        public domain
    reference/rehosted/tod_seattle/   seattle_mount_baker_2014, seattle_othello_2012,         King County terms (copy,
                                      seattle_roosevelt_2012 (post hoc)                       distribute; no sale) + PDDL
    reference/rehosted/tod_sanfrancisco/ sf_balboa_park_2009, sf_glen_park_2012 (post hoc)    ODC PDDL 1.0

Not rehosted (terms do not allow redistribution, reserve all rights, or state no licence for the layers used): New
York, Philadelphia, Chicago, Saint Paul. Those places
are fetched live only; if the live fetch fails they are left out and flagged.

What a copy holds (de-identified, as for Charlotte): the columns the station model reads, plus the scripted big-lot
check's lot inputs, so R1-R4 run on the copy exactly as on the counted tables:
    lots:   row (index), group, band, in_reform_area, implausible, acres_land, homes_existing, homes_before_win,
            homes_after_win, r1_not_homes, and units_now where R4 has a property-file unit count (Denver, Portland)
    events: lot_index (= row), homes, permit_year, completed_year, preferred, match where the counted file has it, and
            r2_zeroed where R2 runs (Denver).
            King County cases (Seattle): permit_year carries the station model's matched city-permit year
            (run_tod_station_model.king_permit_years), computed at build time, because that step needs lot points.
No parcel id, address, owner, coordinate, exact distance, stop id, stop name, land use or value is kept. Rows are
re-sorted on the kept columns before numbering, so a row number says nothing about which parcel it is.

R2 (same building, two records) needs lot points, which a copy does not carry. So build() runs R2 on the counted table
and stores, per event, whether R2 zeroed it (events column r2_zeroed, count in the events .meta.json); the big-lot
check applies that flag at R2's place in the rule order (audit 2026-12-14: R2 runs for Denver).

What a fallback run gives: the station model's central only. The fake-stops range needs the counted tables (stop ids),
so a run on copies keeps the last counted fake-stops range, with a dated flag.

San Francisco copies: the SF cases are post hoc and live in candidates/ (suffixed variant files), so the station
model's counted path does not read them; load them with load(case) (the study-set run would need wiring).

Every use prints a [FALLBACK] line with the licence and writes a dated 'saved copy' row to reference/fetch_status.csv.

    uv run --all-extras python -m missing_middleware.tod.rehosted_fallback --build            # every case
    uv run --all-extras python -m missing_middleware.tod.rehosted_fallback --build denver_2018
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from missing_middleware.paths import PROCESSED, REFERENCE

COUNTED = PROCESSED / "tod_station_area"
CANDIDATES = COUNTED / "candidates"
AUSTIN_SWAP = CANDIDATES / "austin_swap"
SF_VARIANTS = CANDIDATES / "variants"
REHOSTED = REFERENCE / "rehosted"
TERMS_DOC = "docs/tod/REHOST_TERMS_CHECK_2026-12-14.md"
TERMS_READ = "2026-12-14"
COPY_DATE = "2026-12-14"

LOT_COLS = ["group", "band", "in_reform_area", "implausible", "acres_land", "homes_existing", "homes_before_win",
            "homes_after_win"]
EVENT_COLS = ["lot_index", "homes", "permit_year", "completed_year", "preferred"]

# place folder -> licence carried over from the sources (short name, legal-code URL, credit line)
PLACES = {
    "tod_denver": {
        "place": "Denver",
        "licence": "CC BY 3.0",
        "licence_url": "https://creativecommons.org/licenses/by/3.0/legalcode",
        "credit": "City of Denver Open Data Catalog (CC BY 3.0); adapted (derived and de-identified)",
    },
    "tod_portland": {
        "place": "Portland",
        "licence": "ODC PDDL 1.0",
        "licence_url": "https://opendatacommons.org/licenses/pddl/1-0/",
        "credit": "City of Portland, PortlandMaps Open Data (PDDL 1.0); adapted (derived and de-identified)",
    },
    "tod_saltlake": {
        "place": "Salt Lake City",
        "licence": "CC BY 4.0",
        "licence_url": "https://creativecommons.org/licenses/by/4.0/legalcode",
        "credit": "Derived from the UGRC SGID under the CC BY 4.0 licence (Housing Unit Inventory: WFRC, MAG, UGRC; "
                  "Salt Lake County LIR parcels); adapted (derived and de-identified)",
    },
    "tod_austin": {
        "place": "Austin",
        "licence": "Public domain (City of Austin Open Data Portal Terms of Use)",
        "licence_url": "https://data.austintexas.gov/stories/s/ranj-cccq",
        "credit": "City of Austin open data; adapted (derived and de-identified)",
    },
    "tod_seattle": {
        "place": "Seattle",
        "licence": "King County terms of use (copy, distribute and use; no sale without a written agreement) and "
                   "ODC PDDL 1.0 (City of Seattle)",
        "licence_url": "https://kingcounty.gov/services/gis/Maps/terms-of-use.aspx",
        "credit": "King County Assessor and King County GIS; City of Seattle (OPCD, SDCI); adapted (derived and "
                  "de-identified)",
    },
    "tod_sanfrancisco": {
        "place": "San Francisco",
        "licence": "ODC PDDL 1.0",
        "licence_url": "https://opendatacommons.org/licenses/pddl/1-0/",
        "credit": "City and County of San Francisco, DataSF (PDDL 1.0); adapted (derived and de-identified)",
    },
}

# case -> (place folder, source folder of the counted files, file-name suffix in that folder)
CASES = {
    "denver_2018": ("tod_denver", COUNTED, ""),
    "portland_2020": ("tod_portland", COUNTED, ""),
    "slc_2010": ("tod_saltlake", COUNTED, ""),
    "austin_2009": ("tod_austin", AUSTIN_SWAP, ""),          # the counted Austin build (city land-use swap)
    "seattle_mount_baker_2014": ("tod_seattle", COUNTED, ""),
    "seattle_othello_2012": ("tod_seattle", COUNTED, ""),
    "seattle_roosevelt_2012": ("tod_seattle", CANDIDATES, ""),              # post hoc set
    "sf_balboa_park_2009": ("tod_sanfrancisco", SF_VARIANTS, "__santarosa_in"),   # post hoc set, primary SF build
    "sf_glen_park_2012": ("tod_sanfrancisco", SF_VARIANTS, "__santarosa_in"),
}
NOT_REHOSTED = {
    "New York": "MapPLUTO archive years (DCP BYTES) say 'All rights reserved'",
    "Philadelphia": "OpenDataPhilly dataset licence: the City 'reserves all rights in the database'",
    "Chicago": "Cook County GIS conditions of use: no right to 'repackage, resell or distribute' without written "
               "permission of the Cook County Board",
    "Saint Paul": "the city's parcel layer (item 307cf26d...) has a blank licence field and its zoning item says only "
                  "'My Use Limitations'; neither is in the city's open data catalog",
}


class FallbackError(RuntimeError):
    pass


def folder(case: str) -> Path:
    return REHOSTED / CASES[case][0]


def files(case: str) -> tuple[Path, Path]:
    d = folder(case)
    return d / f"lots_{case}.parquet", d / f"events_{case}.parquet"


def counted_files(case: str) -> tuple[Path, Path]:
    _, src, sfx = CASES[case]
    return src / f"lots_{case}{sfx}.parquet", src / f"events_{case}{sfx}.parquet"


def licence_line(case: str) -> str:
    p = PLACES[CASES[case][0]]
    return (f"{p['licence']}{' (' + p['licence_url'] + ')' if p['licence_url'] else ''}; source: {p['credit']}; "
            "not covered by the repository's Apache-2.0 licence")


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def counted_available(case: str) -> bool:
    return all(f.exists() for f in counted_files(case))


def log_used(case: str, reason: str, used_by: str = "scripts/run_tod_station_model.py") -> None:
    from missing_middleware import fetch_status as FS
    d = folder(case)
    print(f"[FALLBACK] {case}: station-model inputs read from {d.relative_to(REFERENCE.parent)}/ ({reason}). "
          f"Licence: {licence_line(case)}.", file=sys.stderr, flush=True)
    FS.record("tod", PLACES[CASES[case][0]]["place"], f"{case} station-area inputs", used_by, "saved copy",
              reason=reason, copy_date=COPY_DATE)


def _counted_traits(case: str, src: Path, sfx: str) -> dict:
    """The big-lot check's traits for the counted table (case_traits reads lots_<case>.parquet in src; the SF variants
    carry a suffix, so they are read through a temporary folder of links)."""
    from missing_middleware.tod import big_lot_check as BL
    if not sfx:
        return BL.case_traits(case, src)
    import tempfile
    tmp = Path(tempfile.mkdtemp(prefix="rehost_"))
    for k in ("lots", "events"):
        (tmp / f"{k}_{case}.parquet").symlink_to((src / f"{k}_{case}{sfx}.parquet").resolve())
    return BL.case_traits(case, tmp)


def _counted_log(case: str, src: Path, sfx: str, capture: bool = False):
    """Window totals and rule log on the counted table, as the station model computes them; with capture, also the
    events file's row labels that R2 zeroed."""
    sys.path.insert(0, str(REFERENCE.parent / "scripts"))
    import run_tod_station_model as M
    lf, ef = src / f"lots_{case}{sfx}.parquet", src / f"events_{case}{sfx}.parquet"
    D = pd.read_parquet(lf, columns=LOT_COLS)
    log: list = []
    E = pd.read_parquet(ef)
    traits = dict(_counted_traits(case, src, sfx))      # a copy: case_traits caches its dict
    zeroed: list = []
    if capture:
        traits["r2_capture"] = zeroed
    out = M.event_windows(case, D, "permit_est", src, E=E, traits=traits, log=log)
    return (out, log, set(zeroed)) if capture else (out, log)


def build(case: str) -> dict:
    """Derive the de-identified copy of one case from its counted tables. Returns {file name: sha256}."""
    from missing_middleware.tod import big_lot_check as BL
    sys.path.insert(0, str(REFERENCE.parent / "scripts"))
    import run_tod_station_model as M
    place_dir, src, sfx = CASES[case]
    lf, ef = counted_files(case)
    if not (lf.exists() and ef.exists()):
        raise FallbackError(f"{case}: counted tables missing ({lf.parent})")
    L = pd.read_parquet(lf, columns=LOT_COLS)
    E = pd.read_parquet(ef)
    tr = _counted_traits(case, src, sfx)

    # R2 needs lot points, which the copy does not carry: run it on the counted table now and store, per event, whether
    # R2 zeroed it (events column r2_zeroed); big_lot_check.check applies that flag at R2's place in the rule order
    _, log, zeroed = _counted_log(case, src, sfx, capture=True)
    r2_ran = any(r["rule"] == "R2" and r["ran"] for r in log)

    flag = tr.get("r1_not_homes")
    L["r1_not_homes"] = flag.reindex(L.index).fillna(False).astype(bool) if flag is not None else False
    extra = ["r1_not_homes"]
    if tr.get("units") is not None:
        L["units_now"] = tr["units"].reindex(L.index).astype(float)
        extra.append("units_now")

    ecols = EVENT_COLS + (["match"] if "match" in E else [])
    E = E[ecols].copy()
    if r2_ran:
        E["r2_zeroed"] = E.index.isin(zeroed)
    if M.county_of(case) == "king" and E.permit_year.isna().all():
        E["permit_year"] = M.king_permit_years(case, E, src) if not sfx else np.nan
        if E.permit_year.isna().all():
            raise FallbackError(f"{case}: no King County permit year matched; the copy would differ")

    key = LOT_COLS[:2] + ["in_reform_area", "acres_land", "homes_existing", "homes_before_win", "homes_after_win",
                          "implausible"] + extra
    L = L.sort_values(key, kind="stable")
    row = pd.Series(range(len(L)), index=L.index)
    lots = L.reset_index(drop=True).rename_axis("row")
    for c in ("group", "band"):
        lots[c] = lots[c].astype(str)
    E["lot_index"] = E.lot_index.map(row)
    if E.lot_index.isna().any():
        raise FallbackError(f"{case}: event on a lot missing from the lot table")
    E["lot_index"] = E.lot_index.astype("int64")
    E = E.sort_values(["lot_index", "permit_year", "completed_year", "homes"], kind="stable",
                      na_position="last").reset_index(drop=True)

    d = folder(case)
    d.mkdir(parents=True, exist_ok=True)
    lo, ev = files(case)
    lots.to_parquet(lo, compression="zstd")
    E.to_parquet(ev, compression="zstd", index=False)
    p = PLACES[place_dir]
    out = {}
    for f, what, n, derived in (
            (lo, "one row per lot within 1 mile of a kept stop, with the big-lot check's lot inputs", len(lots), lf),
            (ev, "one row per new-home record placed on a lot (r2_zeroed: R2 zeroed it on the counted table)", len(E), ef)):
        out[f.name] = sha256(f)
        meta = {"title": f"{p['place']} TOD station-area inputs, de-identified ({f.name})", "case": case,
                "contents": what, "rows": int(n), "built": COPY_DATE, "licence": p["licence"],
                "licence_url": p["licence_url"], "credit": p["credit"],
                "apache_note": "Not covered by the repository's Apache-2.0 licence",
                "derived_from": str(derived.relative_to(REFERENCE.parent)),
                "rehost_basis": f"Source terms read {TERMS_READ} ({TERMS_DOC}); owner request 2026-12-14",
                "sha256": out[f.name]}
        if f is lo:
            meta["check_columns"] = extra
            meta["r4_vintage"] = BL.r4_vintage(case) if "units_now" in extra else None
        else:
            meta["r2_zeroed_events"] = int(E["r2_zeroed"].sum()) if "r2_zeroed" in E else 0
        (d / f"{f.name}.meta.json").write_text(json.dumps(meta, indent=2) + "\n")
    return out


def load(case: str, verify: bool = True) -> tuple[pd.DataFrame, pd.DataFrame, dict]:
    """(lots indexed by row with LOT_COLS, events with lot_index = row, big-lot check traits for
    run_tod_station_model.event_windows)."""
    from missing_middleware.tod import big_lot_check as BL
    lo, ev = files(case)
    for f in (lo, ev):
        if not f.exists():
            raise FallbackError(f"fallback file missing: {f}")
        if verify:
            want = json.loads(f.with_name(f.name + ".meta.json").read_text())["sha256"]
            if sha256(f) != want:
                raise FallbackError(f"{f.name}: SHA-256 does not match {f.name}.meta.json")
    meta = json.loads(lo.with_name(lo.name + ".meta.json").read_text())
    L = pd.read_parquet(lo)
    E = pd.read_parquet(ev)
    traits = {"place": BL.place_of(case), "fallback": True}
    if BL.r1_values(traits["place"]) is not None:
        traits["r1_not_homes"] = L["r1_not_homes"].astype(bool)
    if "units_now" in L:
        traits["units"], traits["units_status"] = L["units_now"].astype(float), "ok"
        traits["vintage"] = meta.get("r4_vintage")
    elif case in BL.R4_SOURCES:
        traits["units_status"] = "property file unit count not in the copy"
    return L[LOT_COLS], E, traits


def inputs(case: str, src: Path, use_fallback: bool) -> tuple[pd.DataFrame, pd.DataFrame, dict] | None:
    """The copy for a case when --use-fallback is passed or the counted tables in src are missing or unreadable;
    None means: read the counted tables as usual. Only for the counted source folder of the case."""
    if case not in CASES or Path(src) != CASES[case][1] or CASES[case][2]:
        return None
    lf, ef = counted_files(case)
    reason = "--use-fallback passed" if use_fallback else None
    if reason is None:
        if not (lf.exists() and ef.exists()):
            reason = "counted tables from the live fetch and build are missing"
        else:
            try:
                pd.read_parquet(lf, columns=["band"])
                pd.read_parquet(ef, columns=["lot_index"])
            except Exception as e:  # noqa: BLE001 - any unreadable counted file sends the case to the fallback
                reason = f"counted tables unreadable ({type(e).__name__})"
    if reason is None or not files(case)[0].exists():
        return None
    out = load(case)
    log_used(case, reason)
    return out


def write_windows() -> Path:
    """Committed copy of the northern cluster's windows (reference/tod_station_windows_north.csv), read by
    scripts/station_cases/cluster_north.py when the lot model's table is not on disk (clean checkout)."""
    sys.path.insert(0, str(REFERENCE.parent / "scripts"))
    from station_cases import cluster_north as CN
    if not CN.LOTS.exists():
        raise FallbackError("lot model table missing; windows can only be written where it exists")
    return CN.write_windows_csv()


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if "--build" in sys.argv[1:]:
        print(f"windows: {write_windows()}")
        for c in args or list(CASES):
            for name, h in build(c).items():
                print(f"{name}  {h}")
    else:
        print(__doc__)
