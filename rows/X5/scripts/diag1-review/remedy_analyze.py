"""Summarize remedy.py: SE ratio, coverage and bias/SD, each with its MC SE, per variant and row.

PYTHONPATH=<repo> python remedy_analyze.py FILE [MAXDRAWS]
Rows: theta10 and the effects (block IC differences) and, on S, iie_rr on the log scale
(IC D11/theta11 - D10/theta10), as the engine reports it.
"""
import sys, json
import numpy as np
from tests.studies import mediation_static as study
from tests.studies import _mediation_static_law as law
recs = sorted((json.loads(l) for l in open(sys.argv[1]) if l.strip()), key=lambda r: r["replicate"])
if len(sys.argv) > 2: recs = recs[: int(sys.argv[2])]
name, n = recs[0]["law"], recs[0]["n"]; tr = study.truths(name)
eff = law.effect_names(law.LAWS[name])
rows = {"theta10": (np.array([0, 1, 0.]), None), eff[0]: (np.array([0, 1, -1.]), None),
        eff[1]: (np.array([1, -1, 0.]), None), eff[2]: (np.array([1, 0, -1.]), None)}
if name == "S": rows["iie_rr"] = (None, (0, 1))
VARS = ("tmle", "a_untIC", "wtd", "onestep")
rng = np.random.default_rng(5)
print(f"{name} n={n} draws={len(recs)}; MC SE in brackets (bootstrap for the SE ratio, binomial for coverage, 1/sqrt(R) for bias/SD)")
for arm in recs[0]["arms"]:
    keep = [r for r in recs if "error" not in r["arms"][arm]]
    bad = [r["replicate"] for r in recs if "error" in r["arms"][arm]]
    sd_ = max(r["arms"][arm]["std_maxdiff"] for r in keep)
    icm = {v: max(r["arms"][arm][v]["icmean"] for r in keep) for v in ("tmle", "wtd")}
    print(f" arm {arm}: {len(keep)} fits, {len(bad)} errors; re-implementation vs engine max |diff| {sd_:.1e}; "
          f"max |mean IC| tmle {icm['tmle']:.1e} wtd {icm['wtd']:.1e}")
    for lab, (c, ratio) in rows.items():
        line = []
        for v in VARS:
            P = np.array([r["arms"][arm][v]["psi"] for r in keep]); G = np.array([r["arms"][arm][v]["gram"] for r in keep])
            if ratio is None:
                e = P @ c; var = np.einsum("i,rij,j->r", c, G, c)
            else:
                i, j = ratio; e = np.log(P[:, i] / P[:, j])
                gr = np.stack([1 / P[:, i], -1 / P[:, j]], 1)
                var = gr[:, 0] ** 2 * G[:, i, i] + gr[:, 1] ** 2 * G[:, j, j] + 2 * gr[:, 0] * gr[:, 1] * G[:, i, j]
            s = np.sqrt(var * n / (n - 1) / n)
            t = tr[lab] if ratio is None else np.log(tr["theta11"] / tr["theta10"])
            sd = e.std(ddof=1); ratio_se = s.mean() / sd
            bs = [s[k].mean() / e[k].std(ddof=1) for k in (rng.integers(0, len(e), len(e)) for _ in range(300))]
            cov = np.mean(np.abs(e - t) <= 1.96 * s); R = len(e)
            line.append(f"{v} {ratio_se:.3f}({np.std(bs):.3f}) cov {cov:.3f}({np.sqrt(cov*(1-cov)/R):.3f}) b/SD {(e.mean()-t)/sd:+.3f}({1/np.sqrt(R):.3f})")
        print(f"  {lab:8s} " + " | ".join(line))
