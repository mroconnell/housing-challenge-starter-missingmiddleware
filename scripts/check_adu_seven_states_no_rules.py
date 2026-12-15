"""Audit check (2026-12-14) for docs/adu/SEVEN_STATES_RERUN_PLAN.md: the main case must not move when every Wisconsin
place's rule-derived fields (benchmark flag, bases, today's rates) are blanked, in the engine and in the level inputs."""
import sys; sys.path.insert(0, "scripts"); sys.path.insert(0, ".")
import pandas as pd
import run_adu_seven_states as s
ctx = s.vto.context()
print("area_paths rows:", 0 if ctx["apaths"] is None else len(ctx["apaths"]), None if ctx["apaths"] is None else ctx["apaths"].area_id.unique()[:5])
print("wi columns:", ctx["wi"].columns.tolist())
print("at_benchmark true:", int(ctx["areas"].at_benchmark.sum()))
with s.vto.temp_reference() as ref:
    p = s.fit(ctx, cities=False)
    base = s.engine(ctx, ref, p, True)["central"]
    a = ctx["areas"].copy(); a["at_benchmark"] = False; a["x_basis"] = ""; a["rights_basis"] = ""
    ctx2 = {**ctx, "areas": a}
    blank = s.engine(ctx2, ref, p, True)["central"]
    ctx3 = {**ctx2, "apaths": None}
    nopath = s.engine(ctx3, ref, p, True)["central"]
print(f"main {base:.2f}  rule codes blanked {blank:.2f}  and no observed area paths {nopath:.2f}")
def blank(w):
    w = w.copy(); w[["x_rate", "x_low", "x_high"]] = 0.0; w["at_benchmark"] = False
    for c in ("x_basis", "rights_basis", "x_status"): w[c] = ""
    return w
d2 = {**ctx["d"], "wi": blank(ctx["d"]["wi"])}
ctx4 = {**ctx3, "d": d2, "wi": blank(ctx["wi"])}
with s.vto.temp_reference() as ref:
    full = s.engine(ctx4, ref, p, True)["central"]
print(f"also blanked in the level inputs (x, benchmark, bases): {full:.2f}")
