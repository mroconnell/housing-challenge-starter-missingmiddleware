"""Comparison-state ADU counts, reporting shares and count adjustments, read by script from fetched files.

Owner rule (2026-12-11): the model and tool cannot depend on data that is not fetched programmatically. This
script replaces the counts that were typed into code (statewide_states.SERIES, pooled_regression.COVERAGE,
pooled_revision.VACANT_LOT_SHARE and MINNEAPOLIS_DUPLEX_SHARE) with values parsed from the downloaded sources.

  uv run python scripts/build_state_series.py --fetch   # download every source, then build
  uv run python scripts/build_state_series.py           # build from data/raw

Sources (each module records url, accessed date, bytes and sha256 in its folder's _downloads.json):
  Washington    OFM permits workbook                       missing_middleware/comparison/wa_ofm.py
  Oregon        DLCD HB 4006 summaries (6 PDFs)            missing_middleware/comparison/or_dlcd.py
  Rhode Island  EOH ADU reports 2025 and 2026              missing_middleware/comparison/ri_eoh.py
  Maine, Utah   MOCA 2025 summary; DWS MIH reports          missing_middleware/comparison/me_ut_fetch.py
  Massachusetts EOHLC ADU Tracker CSV                      missing_middleware/comparison/ma_eohlc.py
                (mass.gov refuses scripts: the rehosted copy is read, owner decision 2026-12-10)
  Census 2020 place-code files                             missing_middleware/comparison/census_place_codes.py
  Portland, Denver, Minneapolis demolition and new-house permits, IPEDS HD2023
                                                           missing_middleware/comparison/city_demolitions_fetch.py
  (Seattle OPCD Exhibit 10 is parsed in build_other_cities.py from the PDF its --fetch step downloads.)

Outputs:
  reference/statewide_series_counts.csv    series, year, count, source, sha256
  reference/statewide_series_coverage.csv  series, year, reporting_share, basis
  reference/adu_count_adjustments.csv      name, value, numerator, denominator, basis
"""
from __future__ import annotations

import argparse
import hashlib
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from missing_middleware.comparison import (census_place_codes, city_demolitions_fetch, ma_eohlc,  # noqa: E402
                                           me_ut_fetch, or_dlcd, ri_eoh, wa_ofm)
from missing_middleware.comparison import other_cities as oc  # noqa: E402

RAW = ROOT / "data" / "raw"
REF = ROOT / "reference"
SS = RAW / "statewide_states"
GAZ_COUSUB = RAW / "census_gazetteer_2024" / "2024_Gaz_cousubs_national.zip"
GAZ_PLACE = RAW / "census_gazetteer_2024" / "2024_Gaz_place_national.zip"
B25024 = RAW / "census_acs5_2024_tbsf" / "acsdt5y2024-b25024.dat"
RI_PDFS = [SS / "ri" / n for n in ri_eoh.URLS]
PLACE_CODE_SETS = {SS / "census_place_codes": ("04", "08", "23", "30", "41", "53"),
                   RAW / "madison_like" / "census_place_codes": ("06", "23", "41", "44", "50", "53")}
MINNEAPOLIS_DUPLEX_YEARS = (2021, 2025)


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def fetch(log=print) -> None:
    """Download every source. A network failure on one source is a warning, not a stop: the build then reads the
    file already on disk (if any) and that state's checks decide (see build)."""
    steps = [("WA", lambda: wa_ofm.fetch(SS / "wa")), ("OR", lambda: or_dlcd.fetch(SS / "or")),
             ("RI", lambda: ri_eoh.fetch(SS / "ri", log=log)), ("ME", lambda: me_ut_fetch.fetch_maine(SS / "me", log=log)),
             ("UT", lambda: me_ut_fetch.fetch_utah(SS / "ut", log=log)), ("MA", lambda: ma_eohlc.fetch(SS / "ma", log=log))]
    for folder, states in PLACE_CODE_SETS.items():
        man = folder.parent if folder.parent.name == "madison_like" else None
        steps.append((f"place codes {folder.name}",
                      lambda folder=folder, states=states, man=man:
                      census_place_codes.fetch_place_codes(folder, states, manifest_dir=man, log=log)))
    steps.append(("city demolitions", lambda: city_demolitions_fetch.fetch_all(RAW, log=log)))
    for name, step in steps:
        try:
            step()
        except Exception as e:  # noqa: BLE001  (network or HTTP errors of any kind)
            log(f"WARNING: fetch failed for {name} ({type(e).__name__}: {e}); the build reads the copy on disk, if any")


def minneapolis_duplex_share() -> dict:
    """Share of Minneapolis' counted ADUs (classify_minneapolis, existing lots) whose permit names a two-family
    (TFD) occupancy, 2021-2025. Scripted rule (2026-12-11); the earlier 0.127 (9 of 71) came from reading the
    permit text and could not be reproduced by a rule."""
    raw = pd.read_csv(RAW / "minneapolis_ccs_permits" / "ccs_permits_res_adu_text.csv", dtype=str)
    raw["issueDate"] = pd.to_numeric(raw["issueDate"])
    c = oc.classify_minneapolis(raw)
    occ = raw.groupby("permitNumber")["occupancyType"].first().fillna("").str.strip()
    a, b = MINNEAPOLIS_DUPLEX_YEARS
    s = c[c["counted"].astype(bool) & c["year"].between(a, b)]
    tfd = int(s["permit_id"].map(occ).eq("TFD").sum())
    return dict(name="minneapolis_duplex_share", value=round(tfd / len(s), 3), numerator=tfd, denominator=len(s),
                basis=f"Minneapolis counted ADUs {a}-{b} on a two-family (TFD) occupancy / all counted ADUs "
                      "(CCS permits, classify_minneapolis)")


def vacant_lot_share() -> dict:
    """Median vacant-lot share of ADUs across the cities with a permit-level lot split (AQ-039)."""
    d = pd.read_csv(REF / "madison_like_new_house_lot_split.csv")
    s = d[d["split"].astype(bool)]
    return dict(name="vacant_lot_share", value=round(float(s["vacant_share"].median()), 3), numerator=None,
                denominator=len(s), basis="median vacant_share over the split cities in "
                                          "reference/madison_like_new_house_lot_split.csv (AQ-039)")


def build(log=print, omit_failed_states: bool = False) -> None:
    """Read every state's counts and reporting shares from the fetched files.

    Each state's parser raises if its checks fail (table not found, town sums that miss the published total, a
    stored checksum for a sealed source). By default such a failure stops the build with the state and the check
    named. With omit_failed_states=True (audit 2026-12-11, `--omit-failed-states`) the state is left out of the
    model instead: no counts or shares are written for it, and the omission is printed and recorded in
    reference/statewide_series_omitted.csv. Leaving a test state out changes the model's test set (owner's call)."""
    rows, cov, omitted = [], [], []

    def add(series, counts, src):
        for y, n in sorted(counts.items()):
            rows.append(dict(series=series, year=int(y), count=int(n), source=src.relative_to(ROOT).as_posix(),
                             sha256=sha(src)))

    def wa():
        f = SS / "wa" / wa_ofm.FILENAME
        return [(sid, c, f) for sid, c in wa_ofm.counts(f).items()], []

    def or_():
        return [(or_dlcd.SERIES_KEY, or_dlcd.counts(SS / "or"), sorted((SS / "or").glob("*.pdf"))[0])], []

    def ri():
        pdf = SS / "ri" / "ri_eoh_adu_report_2026.pdf"
        c = [dict(series="RI_statewide", year=y, reporting_share=v,
                  basis="computed: one-unit detached homes in the towns listed in RI EOH ADU reports / "
                        "all of Rhode Island's (AQ-064)")
             for y, v in ri_eoh.reporting_shares(RI_PDFS, GAZ_COUSUB, B25024).items()
             if y >= 2023]  # no town list for 2021-2022 (left at 1.0)
        return [("RI_statewide", ri_eoh.counts(pdf), pdf)], c

    def me():
        m = me_ut_fetch.maine_count(SS / "me")
        c = [dict(series="ME_statewide", year=2025, reporting_share=m["population_share"],
                  basis=f"published: {m['municipalities']} reporting towns' share of Maine's population "
                        "(no town list; a share of people, AQ-064)")]
        return [("ME_statewide", {2025: m["adus"]}, SS / "me" / me_ut_fetch.MAINE_FILE)], c

    def ut():
        u = me_ut_fetch.utah_counts(SS / "ut", GAZ_PLACE, B25024)
        if u["extracts_match_rehosted"]:
            log(f"WARNING: Utah extracts differ from the recorded checksums: {u['extracts_match_rehosted']}")
        c = [dict(series="UT_mih", year=int(r.year), reporting_share=round(float(r.share), 4),
                  basis="computed: one-unit detached homes in the jurisdictions that answered / all of Utah's")
             for r in u["shares"].itertuples()]
        return [("UT_mih", u["counts"], SS / "ut" / me_ut_fetch.UTAH_FILES[2025])], c

    def ma():
        path = SS / "ma" / ma_eohlc.FILENAME
        if not path.exists():
            path = ma_eohlc.REHOSTED  # mass.gov refuses scripts; rehosted copy (owner 2026-12-10, 2026-12-11)
        m = ma_eohlc.count_2025(path)
        sh = ma_eohlc.reporting_share_2025(path, GAZ_COUSUB, B25024)
        c = [dict(series="MA_statewide", year=2025, reporting_share=round(sh["share"], 4),
                  basis=f"computed: one-unit detached homes in the {m['towns']} responding towns "
                        f"({m['mid_year']} mid-year-only towns at half weight) / all of Massachusetts' (AQ-064)")]
        return [("MA_statewide", {2025: m["count"]}, path)], c

    # Audit 2026-12-11: a source file that differs from its recorded checksum is flagged, not fatal; the new file is
    # used when its parse checks pass, and any number it moves is listed by flag_changes below.
    try:
        for name, same in me_ut_fetch.compare_with_rehosted(SS / "me", SS / "ut").items():
            if not same:
                log(f"WARNING: {name} differs from its recorded checksum (reference/source_checksums); new file used")
    except FileNotFoundError:
        pass  # a missing file is reported by that state's own step

    for state, step in (("WA", wa), ("OR", or_), ("RI", ri), ("ME", me), ("UT", ut), ("MA", ma)):
        try:
            series, c = step()
        except Exception as e:  # noqa: BLE001
            msg = f"{state}: {type(e).__name__}: {e}"
            if not omit_failed_states:
                raise SystemExit(f"state check failed, {msg}\n(rerun with --omit-failed-states to leave {state} "
                                 "out of the model with a recorded flag)") from e
            log(f"WARNING: {state} left out of the model ({msg})")
            omitted.append(dict(state=state, reason=msg))
            continue
        for sid, counts, src in series:
            add(sid, counts, src)
        cov.extend(c)
    pd.DataFrame(omitted, columns=["state", "reason"]).to_csv(REF / "statewide_series_omitted.csv", index=False)

    adj = [vacant_lot_share(), minneapolis_duplex_share()]
    flag_changes(rows, cov, adj, log)
    pd.DataFrame(rows).to_csv(REF / "statewide_series_counts.csv", index=False)
    pd.DataFrame(cov).to_csv(REF / "statewide_series_coverage.csv", index=False)
    pd.DataFrame(adj).to_csv(REF / "adu_count_adjustments.csv", index=False)
    log(pd.DataFrame(rows).pivot_table(index="series", columns="year", values="count").to_string())
    log(pd.DataFrame(cov)[["series", "year", "reporting_share"]].to_string(index=False))
    log(pd.DataFrame(adj)[["name", "value", "numerator", "denominator"]].to_string(index=False))


def flag_changes(rows, cov, adj, log=print) -> pd.DataFrame:
    """Compare the new values with the committed tables before they are overwritten (audit 2026-12-11: a source
    that updates, such as the yearly OFM workbook, must never change a number silently). New values are taken;
    every difference is written to reference/statewide_series_fetch_status.csv and printed."""
    new = {("count", r["series"], r["year"]): r["count"] for r in rows}
    new |= {("share", r["series"], r["year"]): r["reporting_share"] for r in cov}
    new |= {("adjustment", r["name"], ""): r["value"] for r in adj}
    old = {}
    for kind, f, key, val in (("count", "statewide_series_counts.csv", ("series", "year"), "count"),
                              ("share", "statewide_series_coverage.csv", ("series", "year"), "reporting_share"),
                              ("adjustment", "adu_count_adjustments.csv", ("name",), "value")):
        if (REF / f).exists():
            for r in pd.read_csv(REF / f).to_dict("records"):
                k = (kind, r[key[0]], int(r[key[1]]) if len(key) > 1 else "")
                old[k] = r[val]
    out = []
    for k in sorted(set(new) | set(old), key=str):
        o, n = old.get(k), new.get(k)
        status = ("new" if o is None else "dropped" if n is None
                  else "unchanged" if abs(float(o) - float(n)) < 1e-9 else "changed")
        out.append(dict(kind=k[0], item=k[1], year=k[2], previous=o, current=n, status=status))
    st = pd.DataFrame(out)
    st.to_csv(REF / "statewide_series_fetch_status.csv", index=False)
    moved = st[st.status.ne("unchanged")]
    if len(moved):
        log(f"WARNING: {len(moved)} fetched values differ from the committed tables (taken; see "
            "reference/statewide_series_fetch_status.csv):")
        log(moved.to_string(index=False))
    return st


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--fetch", action="store_true")
    ap.add_argument("--omit-failed-states", action="store_true",
                    help="leave a state that fails its checks out of the model (recorded), instead of stopping")
    a = ap.parse_args()
    if a.fetch:
        fetch()
    build(omit_failed_states=a.omit_failed_states)


if __name__ == "__main__":
    main()
