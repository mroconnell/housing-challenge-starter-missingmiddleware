"""ACS gate in the 50-state range test (docs/shared/BASELINE_ACS_GATE_PLAN.md, locked 55dce779; audit cleared).

    uv run python scripts/fetch_acs_gate_b25034.py     # once, needs CENSUS_API_KEY
    uv run python scripts/run_baseline_acs_gate.py

For every state and start year t in 2016-2020: ungated forecast = the state's flat 3-year average (t-2..t) x 5; gated =
ungated + sum over flagged permit places of (ACS low pace - own 3-year average) x 5 where positive. A permit place is
flagged when its permits for Y0-1..V-1 are below the ACS low estimate (estimate - 90% margin) of homes built Y0..V in
the release ending V = t-1; its pace = low / (V - Y0 + 1). Outcome = published state total t+1..t+5. Range: method A
(pooled log ratios of the other 50 states, q calibrated by inner leave-one-state-out to >= 90%).
Wisconsin 2027-2031: the same gate on release 2020-2024 (built 2020 or later, permits 2019-2023, divisor 5), added to
the state flat 3-year total; range = today's round-4 method A multipliers (audit fix 3).
Outputs: reference/baseline_acs_gate_{checks,summary,flags,unmatched}.csv
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import run_baseline_bakeoff as P1  # noqa: E402
import run_baseline_range_similar as R3  # noqa: E402
from missing_middleware.foundation import parsers  # noqa: E402
from missing_middleware.paths import RAW, REFERENCE  # noqa: E402

WI = "55"
STARTS = (2016, 2017, 2018, 2019, 2020)
NEWEST_FIRST_YEAR = {2015: 2014, 2016: 2014, 2017: 2014, 2018: 2014, 2019: 2014, 2024: 2020}
R4_LOW, R4_HIGH = 0.455648, 1.765042
UNITS = ["1unit_units", "2units_units", "3_4units_units", "5plus_units"]


def load_place_permits() -> pd.DataFrame:
    """Census place permits, every state, 2012-2025, keyed by the ACS geography each permit place pairs with."""
    frames = []
    for f in sorted((RAW / "census_bps_place_us").glob("*a.txt")):
        d = parsers.read_bps(f, "place", state_fips=None)
        d["year"] = int(f.name[2:6])
        frames.append(d)
    d = pd.concat(frames, ignore_index=True)
    for c in ("state_fips", "county_fips", "fips_place", "fips_mcd", "name"):
        d[c] = d[c].astype(str).str.strip()
    d = d[(d["fips_place"] != "99990") & ~d["name"].str.contains("County|Balance", case=True) |
          d["name"].isin(["Mecklenburg County", "Arlington County"])]
    # One identity per permit place across years (state + Census permit id): Census left the place code blank in some
    # years (e.g. Wisconsin before 2022), so the ACS geography is fixed from any year that has it, else the latest year.
    d["bps_id"] = d["bps_id"].astype(str).str.strip()
    d["pid"] = d["state_fips"] + "|" + d["bps_id"]
    pl = d[d["fips_place"].str.strip("0") != ""].sort_values("year").groupby("pid")["fips_place"].last()
    last = d.sort_values("year").groupby("pid")[["county_fips", "fips_mcd"]].last()
    geo = last.join(pl.rename("place_code"))
    gid = np.where(geo["place_code"].notna(), "place|" + geo.index.str[:2] + geo["place_code"].fillna("").str.zfill(5),
                   "cousub|" + geo.index.str[:2] + geo["fips_mcd"].str.zfill(5))
    d["acs_geoid"] = d["pid"].map(pd.Series(gid, index=geo.index))
    d["units"] = d[UNITS].astype(float).sum(axis=1)
    return d.groupby(["state_fips", "acs_geoid", "year"], as_index=False).agg(units=("units", "sum"), name=("name", "first"))


def load_acs(release: int) -> pd.DataFrame:
    out = []
    for geo in ("place", "cousub"):
        a = pd.read_csv(RAW / "acs_gate_b25034" / f"b25034_{release}_{geo}.csv", dtype=str)
        # county subdivision codes are unique within a state; county is left out so Connecticut's 2022 county change
        # (planning regions) does not break the pairing
        gid = a["state"] + a["place"] if geo == "place" else a["state"] + a["county subdivision"]
        e, m = a["B25034_002E"].astype(float), a["B25034_002M"].astype(float)
        out.append(pd.DataFrame({"acs_geoid": geo + "|" + gid, "est": e, "moe": m.where(m >= 0, 0.0)}))
    a = pd.concat(out, ignore_index=True)
    a = a[a["est"] >= 0]
    a["low"] = (a["est"] - a["moe"]).clip(lower=0.0)
    return a.drop_duplicates("acs_geoid").set_index("acs_geoid")


def gate(perm: pd.DataFrame, t: int, release: int) -> pd.DataFrame:
    """Per permit place: flag, ACS low pace, own 3-year average, five-year addition, for a forecast made at end of t."""
    y0 = NEWEST_FIRST_YEAR[release]
    years = release - y0 + 1                                  # divisor (audit fix 2)
    acs = load_acs(release)
    p = perm[perm["year"].between(y0 - 1, release - 1)].groupby(["state_fips", "acs_geoid"])["units"].sum()
    own = perm[perm["year"].between(t - 2, t)].groupby(["state_fips", "acs_geoid"])["units"].sum() / 3
    g = pd.DataFrame({"permits_window": p}).join(own.rename("own_3y"), how="outer").fillna(0.0).reset_index()
    g["matched"] = g["acs_geoid"].isin(acs.index)
    g = g.join(acs[["est", "moe", "low"]], on="acs_geoid")
    g["flag"] = g["matched"] & (g["permits_window"] < g["low"])
    g["acs_pace"] = g["low"] / years
    g["add_5y"] = np.where(g["flag"], np.maximum(g["acs_pace"] - g["own_3y"], 0.0) * 5, 0.0)
    return g.assign(start=t, release=release, divisor=years)


def calibrated(groups: dict, j: str) -> tuple[float, float]:
    tr = {i: v for i, v in groups.items() if i != j}
    allv = np.concatenate(list(tr.values()))
    q, _ = R3.calibrate_pool(tr, lambda i: (np.concatenate([v for k, v in tr.items() if k != i]), None), sorted(tr))
    return R3.pool_interval(allv, None, q)


def main() -> None:
    u, _ = P1.read_state_permits()
    st = u.groupby(["state", "year"])["units"].sum()
    perm = load_place_permits()
    flags, rows, unmatched = [], [], []
    for t in STARTS:
        g = gate(perm, t, t - 1)
        flags.append(g)
        um = g[g["permits_window"] + g["own_3y"] > 0].groupby("state_fips").agg(
            permit_places=("acs_geoid", "size"), no_acs_match=("matched", lambda s: int((~s).sum())))
        unmatched.append(um.assign(start=t).reset_index())
        add = g.groupby("state_fips")["add_5y"].sum()
        nflag = g.groupby("state_fips")["flag"].sum()
        for s in sorted(u["state"].unique()):
            base = st.loc[s].loc[t - 2:t].mean() * 5
            actual = st.loc[s].loc[t + 1:t + 5].sum()
            rows.append(dict(state=s, start=t, ungated=base, gated=base + add.get(s, 0.0), actual=actual,
                             places_flagged=int(nflag.get(s, 0)), gate_add=add.get(s, 0.0)))
    c = pd.DataFrame(rows)
    out = []
    for kind in ("ungated", "gated"):
        c[f"lr_{kind}"] = np.log(c["actual"] / c[kind])
        groups = {s: d[f"lr_{kind}"].to_numpy() for s, d in c.groupby("state")}
        for s in groups:
            lo, hi = calibrated(groups, s)
            m = c["state"] == s
            c.loc[m, f"low_{kind}"] = c.loc[m, kind] * np.exp(lo)
            c.loc[m, f"high_{kind}"] = c.loc[m, kind] * np.exp(hi)
            c.loc[m, f"hit_{kind}"] = (groups[s] >= lo) & (groups[s] <= hi)
            c.loc[m, f"width_{kind}"] = np.exp(hi - lo)
        o = c[c["state"] != WI]
        w = c[c["state"] == WI]
        out.append(dict(version=kind, checks_50=len(o), coverage_50=o[f"hit_{kind}"].mean(),
                        median_width_high_over_low=o.groupby("state")[f"width_{kind}"].first().median(),
                        wi_checks_held=int(w[f"hit_{kind}"].sum()), wi_checks=len(w),
                        wi_width=float(w[f"width_{kind}"].iloc[0])))
    # Wisconsin 2027-2031 (audit fix 3: today's round-4 multipliers, central changed only)
    g = gate(perm[perm["state_fips"] == WI], 2025, 2024)
    flags.append(g)
    base = st.loc[WI].loc[2023:2025].mean() * 5
    for kind, cen in (("ungated", base), ("gated", base + g["add_5y"].sum())):
        o = [r for r in out if r["version"] == kind][0]
        o.update(wi_2027_2031_central=round(cen), wi_2027_2031_low=round(cen * R4_LOW), wi_2027_2031_high=round(cen * R4_HIGH),
                 wi_places_flagged_2024=int(g["flag"].sum()) if kind == "gated" else 0)
    REFERENCE.mkdir(exist_ok=True)
    c.to_csv(REFERENCE / "baseline_acs_gate_checks.csv", index=False)
    pd.DataFrame(out).to_csv(REFERENCE / "baseline_acs_gate_summary.csv", index=False)
    f = pd.concat(flags, ignore_index=True)
    names = perm.drop_duplicates("acs_geoid").set_index("acs_geoid")["name"]
    f["name"] = f["acs_geoid"].map(names)
    f[f["flag"]].to_csv(REFERENCE / "baseline_acs_gate_flags.csv", index=False)
    pd.concat(unmatched, ignore_index=True).to_csv(REFERENCE / "baseline_acs_gate_unmatched.csv", index=False)
    print(pd.DataFrame(out).T.to_string())


if __name__ == "__main__":
    main()
