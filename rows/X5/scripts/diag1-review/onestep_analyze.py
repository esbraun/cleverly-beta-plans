"""Summarize onestep.py: TMLE and one-step SD/eff, mean and RMS SE/eff, SE ratio, coverage.

PYTHONPATH=<repo> python onestep_analyze.py FILE [MAXDRAWS]
"""
import sys, json
import numpy as np
from tests.studies import mediation_static as study
recs = [json.loads(l) for l in open(sys.argv[1]) if l.strip()]
recs.sort(key=lambda r: r["replicate"])
if len(sys.argv) > 2: recs = recs[: int(sys.argv[2])]
name, n = recs[0]["law"], recs[0]["n"]
tr = study.truths(name)
arms = list(recs[0]["arms"])
rng = np.random.default_rng(3)
print(f"{name} n={n} draws={len(recs)}")
for arm in arms:
    keep = [r for r in recs if "error" not in r["arms"][arm]]
    lev = np.array([r["arms"][arm]["lev10"] for r in keep])
    print(f" arm {arm} ({len(keep)} fits; b-tilt max single-row leverage, block (1,0): median {np.median(lev):.3f}, 90% {np.quantile(lev, .9):.3f})")
    for lab in ("theta10", "ide", "iie", "theta11", "ite"):
        a = np.array([r["arms"][arm][lab] for r in keep])
        eff = study.efficient_sd(f"{name}_{lab}", n)
        assert np.allclose(a[:, 1], a[:, 2] * np.sqrt(n / (n - 1)), rtol=1e-9), "engine SE differs from sd(IC, ddof=1)/sqrt(n)"
        out = []
        for kind, (e, s) in (("tmle", (a[:, 0], a[:, 1])), ("1step", (a[:, 3], a[:, 4]))):
            def st(i):
                sd = e[i].std(ddof=1)
                return (sd / eff, s[i].mean() / eff, np.sqrt((s[i] ** 2).mean()) / eff, s[i].mean() / sd,
                        np.mean(np.abs(e[i] - tr[lab]) <= 1.96 * s[i]), (e[i].mean() - tr[lab]) / sd)
            p = st(np.arange(len(e))); b = np.array([st(rng.integers(0, len(e), len(e))) for _ in range(300)]).std(0)
            out.append(f"{kind}: SD/eff {p[0]:.3f}±{b[0]:.3f} SE/eff {p[1]:.3f} rms {p[2]:.3f} ratio {p[3]:.3f}±{b[3]:.3f} cov {p[4]:.3f} bias/SD {p[5]:+.3f}")
        # paired: correlation of the TMLE and one-step estimates
        rho = np.corrcoef(a[:, 0], a[:, 3])[0, 1]
        print(f"  {lab:8s} " + " | ".join(out) + f" | corr {rho:.3f}")
