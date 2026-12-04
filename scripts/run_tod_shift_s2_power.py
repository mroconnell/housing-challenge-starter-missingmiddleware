"""TOD shift tests, S2 power check (docs/tod/SHIFT_TEST_PLAN.md section 4, S2; power first). No real-window estimate.

S2 asks whether the comparison stops' places lost building against the rest of their metro (Census permits). Only
Chicago 2015 has its comparison stops in other permit places (73 of 74 stops, 40 inner Cook suburbs); Seattle has 2 of
10; every other place's comparison stops are in the reform city itself, where S2 cannot split them ("not measurable").

Chicago: the 40 comparison suburbs together, against the other permit places of the Chicago metro (CBSA 16980, the
City of Chicago left out), new homes per 1,000 2010 homes a year, after 5 years minus before 5 years. Noise: the same
statistic at fake reform years 2005-2020 except the real one (2015). Smallest detectable shift = 2.486 x SD (as S3).
Largest plausible shift, for scale: the whole Chicago 1/4-mile effect (extra homes per 100 lot acres a year) taken out
of all the comparison stops' land, within 1/4 mile and within 1 mile (lot table acres), per 1,000 suburb homes a year.

    OMP_NUM_THREADS=1 uv run --all-extras python scripts/run_tod_shift_s2_power.py -> reference/tod_shift_s2_power.csv
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
from missing_middleware.paths import REFERENCE  # noqa: E402

Z, REAL, CHICAGO = 2.486, 2015, "1714000"
YEARS = list(range(2000, 2026))


def window_change(d: pd.Series, e: int) -> float:
    return float(d.loc[e + 1:e + 5].mean() - d.loc[e - 5:e - 1].mean())


def group_rate(W: pd.DataFrame, hu: pd.Series, ids: list[str]) -> tuple[pd.Series, int]:
    w = W.reindex(index=ids, columns=YEARS)
    ok = [i for i, o in zip(ids, w.notna().all(axis=1)) if o]
    return w.loc[ok].sum() / hu.loc[ok].sum() * 1000, len(ok)


def main() -> None:
    import run_tod_causal_citywide as T
    from station_cases import chicago as CH
    _, panel, pl, _ = T.bps_tables()
    st = pl.set_index("geoid")
    m = st[st.cbsa == st.loc[CHICAGO, "cbsa"]]
    base = m.place_name.str.replace(r"\s+(city|village|town)$", "", regex=True)
    G = list(m.index[base.isin(set(CH.COMPARISON_PLACES))])
    R = [g for g in m.index if g not in G and g != CHICAGO]
    W = panel.pivot(index="geoid", columns="year", values="units")
    (rg, ng), (rr, nr) = group_rate(W, st.hu10, G), group_rate(W, st.hu10, R)
    fakes = pd.Series({e: window_change(rg - rr, e) for e in range(2005, 2021) if e != REAL})
    sd = float(fakes.std(ddof=1))
    L = pd.read_parquet(ROOT / "data" / "processed" / "tod_station_area" / "lots_chicago_2015.parquet",
                        columns=["group", "band", "acres"])
    E = pd.read_csv(REFERENCE / "tod_station_area_effects_by_city.csv")
    eff = float(E[(E.city == "chicago_2015") & (E.band == "0-1/4")].effect_per_100_acres.iloc[0])
    acres = L[L.group == "comparison"].groupby("band").acres.sum()
    homes = float(st.loc[[g for g in G if g in st.index], "hu10"].sum())
    rows = [{"item": "comparison suburbs with a full permit series", "value": ng},
            {"item": "rest-of-metro places with a full permit series", "value": nr},
            {"item": "fake reform years", "value": len(fakes)},
            {"item": "noise SD, per 1,000 suburb homes a year", "value": sd},
            {"item": "smallest detectable shift (2.486 x SD)", "value": Z * sd}]
    for lab, a in (("1/4 mile", acres["0-1/4"]), ("1 mile", acres.sum())):
        v = eff * a / 100 / homes * 1000
        rows += [{"item": f"largest plausible shift, whole effect out of comparison land within {lab}", "value": v},
                 {"item": f"detectable / largest plausible, {lab}", "value": Z * sd / v}]
    out = pd.DataFrame(rows)
    out.to_csv(REFERENCE / "tod_shift_s2_power.csv", index=False)
    print(out.round(2).to_string(index=False))


if __name__ == "__main__":
    main()
