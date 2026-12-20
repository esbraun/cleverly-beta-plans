"""Cheap re-read of the D-F18-2 dev records under other multipliers and floors (no fits).

Run from the r1s worktree: PYTHONPATH=src:.:<plans d1> python reread.py <out.json> <shard roots...>
Emulates each interval from (psi, se_ic, mult, df, c_fac, allowance) as parity.py verified.
"""
import gzip, json, math, sys, glob, collections
import numpy as np
from scipy import stats
from scipy.special import expit, logit
import d1_select as d1
from tests.studies import sparse_arm_support as s

Z = stats.norm.ppf(0.975)
def q(df): return Z if not np.isfinite(df) else stats.t.ppf(0.975, df)
def lgt(psi, se, df):
    if not (0 < psi < 1): return math.nan, math.nan
    c = logit(psi); h = q(df) * se / (psi * (1 - psi)); return expit(c - h), expit(c + h)
def interval(full, rec, recs, m):
    se = rec["se_ic"] * math.sqrt(m); df = rec["df"]; stem = full.split("[")[0]
    if stem == "att" or (stem in ("ate", "ey1", "ey0", "ey") and _sym(rec)):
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
def _sym(rec):
    # clustered fits read the identity t (parity.py); detect by the record itself
    h = q(rec["df"]) * rec["se"]
    return abs((rec["psi"] - h) - rec["lo"]) < 1e-8 and abs((rec["psi"] + h) - rec["hi"]) < 1e-8

def mult(rec, b, kappa_scale):
    if rec["scales"] != 1.0 or not np.isfinite(rec["c_fac"]): return 1.0
    kap = rec["allowance"] * kappa_scale  # allowance = 0 (b) + kappa term on varying clustered fits
    return 1.0 + (2.0 + b + kap) / max(rec["c_fac"], 1.01)

pool = d1.pool(); truths = s.inputs()["truths"]
data = d1._load(sys.argv[2:], ["dev"])
VAR = "k20"
B_GRID = (-1.0, -0.5, 0.0, 1.0); K_GRID = (1.0, 0.0)
out = {}
for name, rows in sorted(data.items()):
    cell, role = pool[name]
    truth = truths[d1.SCALE_TRUTH if name in d1.SCALE_ARMS else name]
    for est in cell.estimands:
        if est not in truth: continue
        t = float(truth[est])
        recs = [(r["variants"][VAR], r["variants"]["raw"]) for r in rows if VAR in r["variants"] and est in r["variants"][VAR]]
        if not recs: continue
        k = [a[est] for a, _ in recs]
        # parity at shipped constants
        par = max(max(abs(interval(est, rk, a, rk["mult"])[0] - rk["lo"]), abs(interval(est, rk, a, rk["mult"])[1] - rk["hi"]))
                  for (a, _), rk in zip(recs, k) if np.isfinite(rk["lo"]) and np.isfinite(rk["se_ic"]))
        clab = np.array([r["c_lab"] for r in k]); sup = np.array([r["sup"] for r in k]) == 1
        lab = np.array([r["lab"] for r in k]) == 1; psi = np.array([r["psi"] for r in k])
        base_ok = sup & (~lab | np.array([r["status"] == "sparse_arm_plugin" for r in k]))
        entry = {"role": role, "cf": cell.cross_fit, "id": cell.clustered, "n_draws": len(k), "parity": par,
                 "clab_q": [float(x) for x in np.nanquantile(clab, [0.05, 0.5])], "readings": {}}
        for b in B_GRID:
            for ks in K_GRID:
                if ks == 0.0 and not cell.clustered: continue
                cov, hw = [], []
                for (a, _), rk in zip(recs, k):
                    m = mult(rk, b, ks)
                    lo, hi = interval(est, rk, a, m) if np.isfinite(rk["se_ic"]) else (math.nan, math.nan)
                    cov.append(lo <= t <= hi); hw.append((hi - lo) / (2 * q(rk["df"])))
                cov = np.array(cov); hw = np.array(hw)
                entry["readings"][f"b{b:+.1f}_k{ks:.0f}"] = {"cov": cov.tolist(), "hw": hw.tolist()}
        entry["psi"] = psi.tolist(); entry["clab"] = clab.tolist(); entry["base_ok"] = base_ok.tolist()
        entry["cfac"] = [r["c_fac"] for r in k]
        entry["raw_cov"] = [bool(r["lo"] <= t <= r["hi"]) for _, r in ((a, raw[est]) for a, raw in recs)]
        out[f"{name}:{est}"] = entry
json.dump(out, open(sys.argv[1], "w"))
print(len(out), "readings; max parity", max(e["parity"] for e in out.values()))
