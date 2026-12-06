"""Read S1 outputs (one <cell>.jsonl per cell in a directory) and apply the declared gates."""
import json, sys, glob, os
import numpy as np
from scipy.stats import beta, norm
from s1 import CELLS, sizes, truth

def cp(k, n, a=0.01):
    lo = beta.ppf(a / 2, k, n - k + 1) if k > 0 else 0.0
    hi = beta.ppf(1 - a / 2, k + 1, n - k) if k < n else 1.0
    return lo, hi

def main(d):
    T = {"iid": truth("iid"), "re": truth("re")}
    rng = np.random.default_rng(1)
    res = {}
    print("| cell | R | errors | J | J_eff | supported share | coverage (99% CP) | SE ratio (99% boot) | predicted ratio (iid giant, from pieces) | bias / MC SE | leverage-adjusted coverage (normal) | leverage-adjusted SE ratio |")
    print("| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |")
    for cell, (law, design, cf) in CELLS.items():
        f = os.path.join(d, cell + ".jsonl")
        if not os.path.exists(f):
            continue
        rows = [json.loads(l) for l in open(f) if l.strip()]
        ok = [r for r in rows if "psi" in r]
        psi = np.array([r["psi"] for r in ok]); se = np.array([r["se"] for r in ok])
        cov = np.array([r["lo"] <= T[law] <= r["hi"] for r in ok])
        sup = np.mean([r["label"] == "supported" for r in ok])
        ratio = np.sqrt(np.mean(se**2)) / psi.std(ddof=1)
        boot = []
        for _ in range(2000):
            i = rng.integers(0, len(ok), len(ok)); boot.append(np.sqrt(np.mean(se[i]**2)) / psi[i].std(ddof=1))
        blo, bhi = np.quantile(boot, [0.005, 0.995])
        sz = sizes(design); J = sz.size; H = float(((sz / sz.sum())**2).sum())
        pred = float("nan")
        if law == "iid" and design.startswith("giant"):
            # M1 from pieces (review 1, B1): per-row curve variances on the giant's rows and the rest
            n = sz.sum(); Ng = sz.max(); No = n - Ng; s_ = Ng / n
            vg = np.mean([r["icvar_largest"] for r in ok]); vo = np.mean([r["icvar_other"] for r in ok])
            pred = np.sqrt(J / (J - 1) * ((1 - s_) ** 2 * Ng * vg + s_ ** 2 * No * vo + No * vo) / (Ng * vg + No * vo))
        lev = np.array([r["se_lev"] for r in ok])
        lev_cov = float(np.mean([abs(p - T[law]) <= 1.959964 * l for p, l in zip(psi, lev)]))
        clo, chi = cp(int(cov.sum()), len(cov))
        bz = (psi.mean() - T[law]) / (psi.std(ddof=1) / np.sqrt(len(psi)))
        res[cell] = dict(R=len(ok), errors=len(rows) - len(ok), cov=float(cov.mean()), cov_hi=chi, ratio=ratio, ratio_lo=blo, ratio_hi=bhi, sup=sup, pred=pred)
        print(f"| {cell} | {len(ok)} | {len(rows)-len(ok)} | {J} | {1/H:.1f} | {sup:.3f} | {cov.mean():.3f} ({clo:.3f}, {chi:.3f}) | {ratio:.3f} ({blo:.3f}, {bhi:.3f}) | {pred:.3f} | {bz:+.1f} | {lev_cov:.3f} | {np.sqrt(np.mean(lev**2))/psi.std(ddof=1):.3f} |")
    print()
    ctrl = ["iid_single", "iid_equal201", "re_equal100"]
    cvalid = all(c in res and res[c]["cov_hi"] >= 0.93 and res[c]["ratio_hi"] >= 0.93 and res[c]["errors"] == 0 for c in ctrl)
    print("G0 controls valid:", cvalid, {c: (round(res[c]["cov"], 3), round(res[c]["ratio"], 3)) for c in ctrl if c in res})
    gated = ["iid_giant0.7", "iid_giant0.9", "iid_fewlarge", "re_fewlarge", "re_giant0.5"]
    print("G1 cells' errored replicates:", {c: res[c]["errors"] for c in gated if c in res})
    conf = [c for c in gated if c in res and res[c]["sup"] >= 0.95 and res[c]["cov_hi"] < 0.90]
    print("G1 confirming cells (supported, coverage 99% upper < 0.90):", conf)
    print("VERDICT:", "inconclusive (a control failed)" if not cvalid else ("blocker confirmed" if conf else "alarm not confirmed"))
    mech = {c: res[c]["ratio_lo"] <= res[c]["pred"] <= res[c]["ratio_hi"] for c in res if c.startswith("iid_giant")}
    print("M1 (reported) iid giant cells, prediction from the measured curve variances inside the 99% SE-ratio interval:", mech)

if __name__ == "__main__":
    main(sys.argv[1])
