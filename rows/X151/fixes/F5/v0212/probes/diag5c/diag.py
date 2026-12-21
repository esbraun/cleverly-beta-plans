"""Diagnosis 5c: re-read S'/W under the 5c candidates with the registered and corrected bars.

usage: diag.py <dev|held> <out.json> [d1]   (d1: read the D-F18-2 k20 records, today's constants)
"""
import sys, pickle, json, math, gzip
from pathlib import Path
import numpy as np
from scipy import stats
sys.path.insert(0, "<scratch>/wt-read/rows/X151/fixes/F5/v0212")
import d2_select as d2
d1 = d2.d1
s = d1._study()
SP = "<scratch>"
sub, out = sys.argv[1], sys.argv[2]
mode = sys.argv[3] if len(sys.argv) > 3 else "d2"
if mode == "d1":
    seen = {}
    for root in (f"{SP}/d1out0/rows/X151/fixes/F18/d1/out", f"{SP}/d1out1/rows/X151/fixes/F18/d1/out"):
        for path in sorted(Path(root, sub).glob("*.jsonl.gz")):
            name = "S:" + path.name.rsplit(".", 3)[0]
            for line in gzip.open(path, "rt"):
                row = json.loads(line)
                seen.setdefault(name, {})[row["rep"]] = row
    data = {n: [r[k] for k in sorted(r)] for n, r in seen.items()}
    keys = ["today"]
else:
    data = pickle.load(open(f"{SP}/diag5c/sw_{sub}.pkl", "rb"))
    import os
    keys = os.environ["KEYS"].split(",") if os.environ.get("KEYS") else [d2.ckey(c) for c in d2.BASE] + [d2.ckey(("none", "weighted", b)) for b in (-1.0, -0.5, 1.0)]

def cp99(k, n):
    return s.cp(k, n)

def stratum_pass_prob(n, p, bar=0.935):
    # exact P(CP99 lower >= bar) for Binomial(n, p)
    ks = np.arange(n + 1)
    ok = np.array([cp99(int(k), n)[0] >= bar if k > 0 else False for k in ks])
    return float(stats.binom.pmf(ks, n, p)[ok].sum())

def plugin_point(rd, N, gated):
    # plan 6.2's plug-in: the dev point taken as the truth
    Ns = N * rd.supported_share
    x = s.xstar(int(round(Ns)))
    p = float(stats.binom.sf(x - 1, int(round(Ns)), rd.coverage))
    if gated:
        sf = rd.ratio_se * math.sqrt(rd.n / Ns)
        p *= float(stats.norm.cdf((rd.ratio - s.RATIO_BAR) / sf - s.Z_CONF))
    return p

def sized(rd, declared, gated, nmax, fn):
    for N in range(declared, nmax + 1, 400):
        p = fn(rd, N, gated)
        if np.isfinite(p) and p >= 0.90:
            return N
    return None

def limit_predictive(rd, gated):
    # N -> infinity: coverage part P(p > 0.92) under Jeffreys, ratio part Phi((r - 0.92)/sb)
    pc = float(stats.beta.sf(0.92, rd.covered + 0.5, rd.n - rd.covered + 0.5))
    pr = float(stats.norm.cdf((rd.ratio - s.RATIO_BAR) / rd.ratio_se)) if gated else 1.0
    return pc * pr, pc, pr

bars = d1.bar_readings()
gated = d2.gated_readings()
result = {}
for key in keys:
    res = {"readings": {}, "guard_registered": [], "guard_se_sd": [], "validity": []}
    readings = {}
    strat_h, strat_r = {}, {}
    for name, rows in data.items():
        if not name.startswith(("S:", "W:")):
            continue
        truth = d2._sas_truth(name)
        cf = d2._cross_fit(name)
        for est in sorted({e for r in rows for e in r["variants"].get("k20", {})}):
            if est not in truth:
                continue
            recs = d2._records_of(rows, "k20", est)
            if key != "today":
                recs = d2._candidate_records(recs, key, {})
            import os; FL = [float(x) for x in os.environ.get("FLOORS", "20,24,160").split(",")]; fl = d2.floor_of(cf, est, *FL)
            z = d2.arrays(recs, float(truth[est]), fl)
            rd = d2.reading(z, s.boot_seed(name, est))
            readings[f"{name}:{est}"] = rd
            tq = np.array([s.half_width(z)[i] for i in range(0)])  # placeholder
            full = (z["hi"] - z["lo"]) / 2.0
            hw = s.half_width(z)
            qz = float(np.mean((full / hw)[rd.mask]) / d2.Z975) if rd.n > 2 else math.nan
            res["readings"][f"{name}:{est}"] = dict(n=rd.n, k=rd.covered, coverage=rd.coverage, ratio=rd.ratio, ratio_se=rd.ratio_se,
                                                    width=rd.width_ratio, width_se=rd.width_se, q_over_z=qz, share=rd.supported_share)
            if rd.n < 200:
                continue
            if rd.upper95 < 0.940:
                res["validity"].append(f"{name}:{est} coverage {rd.coverage:.3f}")
            if rd.ratio + 1.2816 * rd.ratio_se < 0.97:
                res["validity"].append(f"{name}:{est} SE/SD {rd.ratio:.3f}")
            if rd.width_ratio - 1.2816 * rd.width_se > 1.10:
                res["guard_registered"].append(f"{name}:{est} {rd.width_ratio:.3f}")
            if rd.ratio - 1.2816 * rd.ratio_se > 1.10:
                res["guard_se_sd"].append(f"{name}:{est} {rd.ratio:.3f}")
            grp = d2._bar_group(est)
            fac = np.array([float(r["c_fac"]) for r in recs])
            st = rd.mask & (np.nan_to_num(fac, nan=np.inf) < fl) & (rd.c_lab >= fl)
            if name.startswith("S:") and (name[2:], est) in bars and cf and grp and d2._stratum_cell(name[2:]):
                g = strat_h.setdefault(grp, [0, 0]); g[0] += int(st.sum()); g[1] += int((st & rd.covers).sum())
            # the registered study's stratum: STRATUM_CELLS, con = ate, arm = ey1 and ey0
            if name.startswith("S:") and name[2:] in s.STRATUM_CELLS and est in ("ate", "ey1", "ey0"):
                g = strat_r.setdefault("con" if est == "ate" else "arm", [0, 0]); g[0] += int(st.sum()); g[1] += int((st & rd.covers).sum())
    res["stratum_harness"] = {g: dict(n=n, k=k, cov=k / n if n else None, lo99=cp99(k, n)[0] if n else None) for g, (n, k) in strat_h.items()}
    res["stratum_registered"] = {g: dict(n=n, k=k, cov=k / n if n else None, lo99=cp99(k, n)[0] if n else None) for g, (n, k) in strat_r.items()}
    b1 = []
    for cell, est, gr, declared, nmax in gated:
        rd = readings.get(f"{cell}:{est}")
        if rd is None or rd.n < 200:
            b1.append(dict(reading=f"{cell}:{est}", unread=True)); continue
        npred = sized(rd, declared, gr, nmax, d2._plugin)
        npt = sized(rd, declared, gr, nmax, plugin_point)
        lim, pc, pr = limit_predictive(rd, gr)
        b1.append(dict(reading=f"{cell}:{est}", declared=declared, nmax=nmax, n=rd.n, k=rd.covered, cov=rd.coverage, ratio=rd.ratio, sb=rd.ratio_se,
                       N_predictive=npred, N_point=npt, p_pred_declared=d2._plugin(rd, declared, gr), p_point_declared=plugin_point(rd, declared, gr),
                       limit=lim, limit_cov=pc, limit_ratio=pr, z_vs_95=(rd.coverage - 0.95) / math.sqrt(0.95 * 0.05 / rd.n)))
    res["b1"] = b1
    ratios = [v["ratio"] for v in res["readings"].values() if v["n"] >= 200 and np.isfinite(v["ratio"])]
    pn = sum(v["n"] for v in res["readings"].values() if v["n"] >= 200)
    pk = sum(v["k"] for v in res["readings"].values() if v["n"] >= 200)
    res["pooled_coverage"] = pk / pn
    res["mean_ratio"] = float(np.mean(ratios))
    result[key] = res
    print(key, "validity", len(res["validity"]), "guardReg", len(res["guard_registered"]), "guardSE", len(res["guard_se_sd"]),
          "strat_h", {g: (v["k"], v["n"], round(v["lo99"], 4)) for g, v in res["stratum_harness"].items()},
          "strat_r", {g: (v["k"], v["n"], round(v["lo99"], 4)) for g, v in res["stratum_registered"].items()},
          "B1pred_fail", sum(1 for b in b1 if not b.get("unread") and b["N_predictive"] is None),
          "B1point_fail", sum(1 for b in b1 if not b.get("unread") and b["N_point"] is None), flush=True)
# stratum power
pw = {}
for n in (352, 366, 718, 1500, 1600, 3000):
    pw[n] = {p: stratum_pass_prob(n, p) for p in (0.94, 0.945, 0.95, 0.955, 0.96)}
result["_stratum_power"] = pw
json.dump(result, open(out, "w"), indent=1, default=str)
print(json.dumps(pw, indent=1))
