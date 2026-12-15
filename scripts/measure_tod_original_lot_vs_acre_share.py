"""Lot-count share vs land-acre share of the 0-1/4 mile band, for the station-area lot tables already built
(data/processed/tod_station_area/lots_*.parquet, the files run_tod_station_model.case_effects reads).

Reads only case, group, band, in_reform_area, acres, acres_land (no homes columns, no implausible flag, which is
derived from new-home counts). Shares are reform-stop lots minus comparison-stop lots, as case_effects' coverage_diff.
New York and Philadelphia: per-rezoning values averaged to the city, as run_tod_station_model.city_level.

    uv run --all-extras python scripts/measure_tod_original_lot_vs_acre_share.py
Output: data/processed/tod_later_round/original_lot_vs_acre_share.csv
"""
from pathlib import Path

import pandas as pd
import pyarrow.parquet as pq

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "data" / "processed" / "tod_station_area"
OUT = ROOT / "data" / "processed" / "tod_later_round"


def shares(f: Path) -> dict:
    cols = [c for c in ("group", "band", "in_reform_area", "acres", "acres_land") if c in pq.read_schema(f).names]
    D = pd.read_parquet(f, columns=cols)
    D = D[D.band == "0-1/4"]
    land = "acres_land" if "acres_land" in D else "acres"
    out = {"case": f.stem.removeprefix("lots_"), "acre_column": land}
    for g in ("reform", "comparison"):
        q = D[D.group == g]
        a = pd.to_numeric(q[land], errors="coerce")
        out[f"{g}_lots"] = len(q)
        out[f"{g}_lot_share"] = q.in_reform_area.mean() if len(q) else float("nan")
        out[f"{g}_acres"] = a.sum()
        out[f"{g}_acre_share"] = a[q.in_reform_area.astype(bool)].sum() / a.sum() if a.sum() > 0 else float("nan")
        out[f"{g}_lots_missing_acres"] = int(a.isna().sum())
    out["lot_share"] = out["reform_lot_share"] - out["comparison_lot_share"]
    out["acre_share"] = out["reform_acre_share"] - out["comparison_acre_share"]
    return out


def main() -> None:
    rows = [shares(f) for f in sorted(SRC.glob("lots_*.parquet"))]
    E = pd.DataFrame(rows)
    E["city"] = E.case.map(lambda c: "New York" if c.startswith("nyc_") else "Philadelphia" if c.startswith("phl_") else c)
    C = E.groupby("city").agg(rezonings=("case", "size"), lot_share=("lot_share", "mean"), acre_share=("acre_share", "mean"),
                              reform_lots=("reform_lots", "sum"), reform_acres=("reform_acres", "sum"),
                              reform_lots_missing_acres=("reform_lots_missing_acres", "sum")).reset_index()
    C["note"] = "reform minus comparison, 0-1/4 mile band; implausible-lot filter not applied; NYC/PHL = mean over rezonings"
    OUT.mkdir(parents=True, exist_ok=True)
    C.round(4).to_csv(OUT / "original_lot_vs_acre_share.csv", index=False)
    print(C.round(3).to_string())


if __name__ == "__main__":
    main()
