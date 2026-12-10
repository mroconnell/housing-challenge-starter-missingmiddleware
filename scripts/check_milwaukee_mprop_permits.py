"""Check of the shared baseline's Milwaukee apartment fix (HOUSING_BASELINE.md step 3a). CHECK ONLY:
this script changes no baseline or tool file. It writes reference/milwaukee_mprop_check_*.csv.

The fix replaces Census (BPS) counts of Milwaukee city homes in 3-4 and 5+ unit buildings with the city's
Master Property file (MPROP) homes by YR_BUILT, shifted one year earlier. This script matches the city's
building permit file (data.milwaukee.gov "buildingpermits", June 2015 - June 2026) to MPROP lot by lot,
by street address, and measures:
  1. the lag from first new-building permit to YR_BUILT;
  2. lots that hold several buildings (MPROP NR_UNITS is the lot total; Census counts per building);
  3. conversions whose YR_BUILT was reset (Census excludes conversions);
  4. phased projects on one lot;
  5. condominium buildings (one MPROP parcel per condo home);
and builds a cleaned Milwaukee series by permit year.

The permit file has no unit count and no parcel number, so the match is by address and units come from
MPROP. Facts checked by hand on the web (conversions, a split parcel, homes still under construction) are
listed in WEB_CHECKED with their sources in docs/shared/MILWAUKEE_MPROP_CHECK.md.

Usage: uv run python scripts/check_milwaukee_mprop_permits.py [--fetch]
"""
from __future__ import annotations

import re
import sys
import urllib.request
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw" / "milwaukee_check_2026_12"
REF = ROOT / "reference"
URLS = {
    "buildingpermits.csv": "https://data.milwaukee.gov/dataset/9bada2e0-fad5-4545-8674-1b2c8c4e9f2f/resource/"
                           "828e9630-d7cb-42e4-960e-964eae916397/download/buildingpermits.csv",
    "mprop.csv": "https://data.milwaukee.gov/dataset/562ab824-48a5-42cd-b714-87e205e489ba/resource/"
                 "0a2c7f31-cd15-4151-8222-09dd57d5f16d/download/mprop.csv",
}
# MPROP land-use codes that are homes: single, condo, two-family, multi-family, residential under construction,
# mixed residential/commercial (MPROP documentation, Appendix G)
HOMES_LU = {8810, 8811, 8820, 8830, 8850, 8899}
# apartment building-type codes seen on apartment parcels; used only to rescue apartments recorded under a
# vacant-lot (8880), under-construction (9850) or parking-lot (7523) land-use code
APT_CODES = {"C021", "C109", "C106", "C105", "C020"}
# hand checks (see the doc for sources)
CONVERSIONS = {"2442_20TH": "Phillis Wheatley School (1902) to 82 homes",
               "1715_37TH": "37th Street School to 49 senior homes",
               "203_BROADWAY": "1925 warehouse to 7 homes (MPROP says 10)"}
UNDER_CONSTRUCTION = [  # new buildings permitted in 2023 that MPROP does not yet show (permit year, homes)
    ("Becher/Lincoln (Bear Development), buildings not yet in MPROP", 2023, 576 - 288),
    ("Rowe MKE, 1845 N Water St", 2023, 220),
    ("RW Apartments, 2323 N Commerce St", 2023, 53),
]


def fetch() -> None:
    RAW.mkdir(parents=True, exist_ok=True)
    for name, url in URLS.items():
        f = RAW / name
        if not f.exists():
            f.write_bytes(urllib.request.urlopen(url, timeout=300).read())


def load_permits() -> pd.DataFrame:
    p = pd.read_csv(RAW / "buildingpermits.csv")
    p["issued"] = pd.to_datetime(p["Date Issued"], errors="coerce")
    addr = p["Address"].str.upper().str.split(",").str[0].str.strip()
    parts = addr.str.extract(re.compile(r"^(\d+)(?:-(\d+))?\s*[A-Z]?\s+([NSEW])\s+(.+?)\s+([A-Z]{2})$"))
    p["num"] = pd.to_numeric(parts[0], errors="coerce")
    p["num_hi"] = pd.to_numeric(parts[1], errors="coerce").fillna(p["num"])
    p["sdir"], p["street"], p["sttype"] = parts[2], parts[3], parts[4]
    p["is_new"] = p["Permit Type"].str.contains("New Construction")
    p["is_alt"] = p["Permit Type"].str.contains("Alteration")
    p["added"] = p["Dwelling units impact"].eq("Added or Gained")
    use = p["Use of Building"].fillna("").str.lower()
    p["one_two_family"] = use.str.contains("one-family|two-family|one family|two family")
    p["accessory"] = use.str.contains("garage|shed|carport|pergola|gazebo|deck|parking lot") & \
        ~use.str.contains("multi|apart|resid")
    return p[p["num"].notna()]


def load_mprop() -> pd.DataFrame:
    cols = ["TAXKEY", "HOUSE_NR_LO", "HOUSE_NR_HI", "SDIR", "STREET", "STTYPE", "C_A_CLASS", "BLDG_TYPE",
            "NR_UNITS", "YR_BUILT", "LAND_USE", "OWNER_NAME_1"]
    m = pd.read_csv(RAW / "mprop.csv", usecols=cols, low_memory=False)
    for c in ["HOUSE_NR_LO", "HOUSE_NR_HI", "NR_UNITS", "YR_BUILT", "LAND_USE", "C_A_CLASS"]:
        m[c] = pd.to_numeric(m[c], errors="coerce")
    m["HOUSE_NR_HI"] = m["HOUSE_NR_HI"].fillna(m["HOUSE_NR_LO"])
    m = m.rename(columns={"SDIR": "sdir", "STREET": "street", "STTYPE": "sttype"})
    for c in ["sdir", "street", "sttype"]:
        m[c] = m[c].astype(str).str.upper().str.strip()
    return m


def attach(U: pd.DataFrame, p: pd.DataFrame) -> pd.DataFrame:
    newp = p[p.is_new]
    rows = []
    for r in U.itertuples():
        s = newp[(newp.sdir == r.sdir) & (newp.street == r.street) & (newp.sttype == r.sttype)]
        exact = s[(s.num <= r.HOUSE_NR_HI) & (s.num_hi >= r.HOUSE_NR_LO) & ~s.accessory]
        near = s[(((s.num - r.HOUSE_NR_LO).abs() <= 40) | ((s.num - r.HOUSE_NR_HI).abs() <= 40)) & ~s.accessory &
                 (s.added | s["Construction Total Cost"].ge(1e6)) & ~s.index.isin(exact.index) &
                 (s.issued.dt.year <= r.YR_BUILT)]   # a nearby permit must come before completion
        alt = p[p.is_alt & p.added & (p.sdir == r.sdir) & (p.street == r.street) & (p.sttype == r.sttype) &
                (p.num <= r.HOUSE_NR_HI) & (p.num_hi >= r.HOUSE_NR_LO)]
        rows.append(dict(
            n_new_permits=len(exact), first_new_exact=exact.issued.min(), first_new_near=near.issued.min(),
            n_one_two_family_permits=int(exact.one_two_family.sum()),
            n_building_addresses=exact.num.nunique(),
            new_permit_years=",".join(str(y) for y in sorted(exact.issued.dt.year.unique())),
            new_permit_uses="; ".join(sorted(exact["Use of Building"].dropna().astype(str).str[:25].unique())),
            n_alteration_adding_homes=len(alt)))
    return U.join(pd.DataFrame(rows, index=U.index))


def main() -> None:
    if "--fetch" in sys.argv or not (RAW / "mprop.csv").exists():
        fetch()
    p, m = load_permits(), load_mprop()
    U = m[m.YR_BUILT.between(2015, 2026) & (m.NR_UNITS >= 3)].copy()
    U = attach(U, p)
    U["key"] = U.HOUSE_NR_LO.astype(int).astype(str) + "_" + U.street
    bt = U.BLDG_TYPE.astype(str)
    U["is_homes"] = U.LAND_USE.isin(HOMES_LU) | (bt.isin(APT_CODES) & U.LAND_USE.isin([7523, 8880, 9850]))
    U["duplicate_parcel"] = U.duplicated(subset=["sdir", "street", "HOUSE_NR_LO", "NR_UNITS"], keep="first")
    U["conversion"] = U.key.isin(CONVERSIONS)
    mf = U.new_permit_uses.str.lower().str.contains("multi|apart|r-?2|mixed|housing|commercial")
    U["one_two_family_lot"] = (U.LAND_USE == 8820) | ((U.n_one_two_family_permits > 0) & ~mf)
    U["permit_date"] = U.first_new_exact.fillna(U.first_new_near)
    U["lag_years"] = U.YR_BUILT - U.permit_date.dt.year
    U["reason"] = np.select([~U.is_homes, U.duplicate_parcel, U.conversion, U.one_two_family_lot],
                            ["not homes", "duplicate parcel", "conversion", "one- and two-family buildings"], "kept")
    keep = U.reason.eq("kept")
    lag_med = U.loc[keep & U.permit_date.dt.year.between(2017, 2023) & U.lag_years.ge(0), "lag_years"].median()
    U["permit_year"] = U.permit_date.dt.year.fillna(U.YR_BUILT - lag_med).astype(int)
    U["permit_year_source"] = np.where(U.permit_date.notna(), "matched permit", f"year built minus {lag_med:.0f}")
    U["size"] = np.where(U.NR_UNITS >= 5, "5plus", "3_4units")
    U.drop(columns=["first_new_exact", "first_new_near"]).sort_values(["reason", "YR_BUILT"]).to_csv(
        REF / "milwaukee_mprop_check_parcels.csv", index=False)

    # series: current fix (all land uses, YR_BUILT - 1), cleaned with the same shift, cleaned by matched permit year
    years = range(2015, 2025)
    cur = U.assign(y=U.YR_BUILT - 1).pivot_table(index="y", columns="size", values="NR_UNITS", aggfunc="sum")
    K = U[keep]
    cln = K.assign(y=K.YR_BUILT - 1).pivot_table(index="y", columns="size", values="NR_UNITS", aggfunc="sum")
    per = K.pivot_table(index="permit_year", columns="size", values="NR_UNITS", aggfunc="sum")
    uc = pd.Series({y: sum(h for _, yy, h in UNDER_CONSTRUCTION if yy == y) for y in years})
    out = pd.DataFrame({
        "current_fix_5plus": cur.get("5plus"), "current_fix_3_4": cur.get("3_4units"),
        "cleaned_shift1_5plus": cln.get("5plus"), "cleaned_shift1_3_4": cln.get("3_4units"),
        "matched_permit_year_5plus": per.get("5plus"), "matched_permit_year_3_4": per.get("3_4units"),
        "under_construction_not_in_mprop_5plus": uc}).reindex(years).fillna(0)
    out["matched_plus_under_construction_5plus"] = out.matched_permit_year_5plus + out.under_construction_not_in_mprop_5plus
    out.index.name = "permit_year"
    out.to_csv(REF / "milwaukee_mprop_check_series.csv")
    print(out.round(0).to_string())

    L = U[keep & U.permit_date.dt.year.between(2017, 2023)]
    lag = pd.crosstab(L.lag_years, L.NR_UNITS >= 100).rename(columns={False: "lots_under_100_homes", True: "lots_100_plus_homes"})
    lag.to_csv(REF / "milwaukee_mprop_check_lag.csv")
    print(lag); print("median lag", lag_med)
    print(U[U.YR_BUILT.between(2016, 2025)].pivot_table(index="YR_BUILT", columns="reason", values="NR_UNITS",
                                                        aggfunc="sum", fill_value=0, margins=True))


if __name__ == "__main__":
    main()
