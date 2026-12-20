"""Re-read the D-F18-2 records (k20) under b and the clustered-term shapes; no fits.

PYTHONPATH=src:.:<plans>/rows/X151/fixes/F18/d1 python reread2.py <block> <out.json> <shard roots...>
Shapes, on a clustered fit whose treatment varies within clusters (allowance > 0 on the record):
  brK   bracket, kappa/c_fac (today's form at K = 2.42; K = 0 is no term)
  trK   transfer, K (1/c_fac - 1/c_lab)+           (D6 arm A1)
  rtK   reference-aware transfer, K (1/c_fac - 1/(df + 1))+, df the shipped capped df
        (= K1 exactly where F1's t binds; K1's lower end elsewhere)
  k1hiK K1's upper end: rtK where F1 binds (df < c_lab - 1), bracket elsewhere
"""
import json, math, sys
import numpy as np
from scipy import stats
from scipy.special import expit, logit
import d1_select as d1
from tests.studies import sparse_arm_support as s

KAPPA = 2.4207294103470627
Z = stats.norm.ppf(0.975)
def q(df): return Z if not np.isfinite(df) else stats.t.ppf(0.975, df)
def lgt(psi, se, df):
    if not (0 < psi < 1): return math.nan, math.nan
    c = logit(psi); h = q(df) * se / (psi * (1 - psi)); return expit(c - h), expit(c + h)
def sym(rec):
    h = q(rec["df"]) * rec["se"]
    return abs((rec["psi"] - h) - rec["lo"]) < 1e-8 and abs((rec["psi"] + h) - rec["hi"]) < 1e-8
def interval(full, rec, recs, m):
    se = rec["se_ic"] * math.sqrt(m); df = rec["df"]; stem = full.split("[")[0]
    if stem == "att" or sym(rec):
        h = q(df) * se; return rec["psi"] - h, rec["psi"] + h
    if stem == "ate":
        if full.startswith("ate["):
            a, b = full[4:-1].split(" vs "); r1, r0 = recs[f"ey[{a}]"], recs[f"ey[{b}]"]
        else:
            r1, r0 = recs["ey1"], recs["ey0"]
        v1, v0, vd = r1["se_ic"]**2, r0["se_ic"]**2, rec["se_ic"]**2
        corr = max(-1, min(1, (v1 + v0 - vd) / (2 * math.sqrt(v1 * v0))))
        dfa = max(df, 5.0)
        l1, u1 = lgt(r1["psi"], math.sqrt(v1 * m), dfa); l0, u0 = lgt(r0["psi"], math.sqrt(v0 * m), dfa)
        p1, p0 = r1["psi"], r0["psi"]; d = p1 - p0
        return (d - math.sqrt(max((p1-l1)**2 + (u0-p0)**2 - 2*corr*(p1-l1)*(u0-p0), 0)),
                d + math.sqrt(max((u1-p1)**2 + (p0-l0)**2 - 2*corr*(u1-p1)*(p0-l0), 0)))
    return lgt(rec["psi"], se, df)

def term(rec, shape, k):
    if rec["allowance"] <= 0: return 0.0
    cf, cl, df = rec["c_fac"], rec["c_lab"], rec["df"]
    binds = abs(df - (cl - 1)) > 1e-9
    if shape == "br": return k
    if shape == "tr": return k * max(1 - cf / cl, 0.0)
    if shape == "rt": return k * max(1 - cf / (df + 1), 0.0)
    if shape == "k1hi": return k * max(1 - cf / (df + 1), 0.0) if binds else k
    raise ValueError(shape)
def mult(rec, b, shape, k):
    if rec["scales"] != 1.0 or not np.isfinite(rec["c_fac"]): return 1.0
    return 1.0 + (2.0 + b + term(rec, shape, k)) / max(rec["c_fac"], 1.01)

B = (-1.0, -0.5, 0.0, 1.0)
SHAPES = [("br", KAPPA), ("br", KAPPA / 2), ("br", 0.0), ("tr", KAPPA), ("rt", KAPPA), ("k1hi", KAPPA),
          ("rt", KAPPA / 2), ("k1hi", KAPPA / 2)]
block, outp, roots = sys.argv[1], sys.argv[2], sys.argv[3:]
pool = d1.pool(); truths = s.inputs()["truths"]
data = d1._load(roots, [block])
out = {}
for name, rows in sorted(data.items()):
    cell, role = pool[name]
    truth = truths[d1.SCALE_TRUTH if name in d1.SCALE_ARMS else name]
    shapes = SHAPES if cell.clustered else [("br", KAPPA)]
    for est in cell.estimands:
        if est not in truth: continue
        t = float(truth[est])
        recs = [r["variants"]["k20"] for r in rows if "k20" in r["variants"] and est in r["variants"]["k20"]]
        raws = [r["variants"]["raw"][est] for r in rows if "k20" in r["variants"] and est in r["variants"]["k20"]]
        k = [a[est] for a in recs]
        e = {"role": role, "cf": cell.cross_fit, "id": cell.clustered,
             "psi": [r["psi"] for r in k], "clab": [r["c_lab"] for r in k], "cfac": [r["c_fac"] for r in k],
             "ok": [bool(r["sup"] == 1 and (r["lab"] == 0 or r["status"] == "sparse_arm_plugin")) for r in k],
             "raw_cov": [bool(r["lo"] <= t <= r["hi"]) for r in raws],
             "raw_hw": [(r["hi"] - r["lo"]) / (2 * q(r["df"])) for r in raws],
             "raw_sup": [bool(r["sup"] == 1 and r["lab"] == 0) for r in raws], "v": {}}
        for b in B:
            for shape, kap in shapes:
                cov, hw = [], []
                for a, rk in zip(recs, k):
                    if not np.isfinite(rk["se_ic"]): cov.append(False); hw.append(math.nan); continue
                    lo, hi = interval(est, rk, a, mult(rk, b, shape, kap))
                    cov.append(bool(lo <= t <= hi)); hw.append((hi - lo) / (2 * q(rk["df"])))
                key = f"b{b:+.1f}|{shape}{kap:.2f}" if cell.clustered else f"b{b:+.1f}"
                e["v"][key] = {"cov": cov, "hw": hw}
        out[f"{name}:{est}"] = e
json.dump(out, open(outp, "w"))
print(block, len(out), "readings")
