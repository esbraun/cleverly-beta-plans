"""Weights that upweight a small high-risk stratum: the plan's E = sum(w y) sum(w)/sum(w^2) passes, the Kish size of the events does not.
Two randomized visits, n = 8,000, 5% stratum (risk .6, weight 5), others risk .01, weight 1. Null effect. Usage: weights.py OUT REPS"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import zlib, warnings
import law
from law import *
S, PH, PL, WT = .05, .6, .01, 5.
TRUTH = (S * WT * PH + (1 - S) * PL) / (S * WT + 1 - S)
def one(arg):
    c, i = arg; rng = np.random.default_rng([237, 99, zlib.crc32(c["name"].encode()), i]); n, p = c["n"], c["p"]
    hi = rng.random(n) < S; W = np.column_stack([hi, rng.normal(size=(n, p - 1))]); w = np.where(hi, WT, 1.)
    A = rng.binomial(1, .5, size=(n, 2)); y = (rng.random(n) < np.where(hi, PH, PL)).astype(float)
    names = [f"W{j}" for j in range(p)]; f = pd.DataFrame({**{k: W[:, j] for j, k in enumerate(names)}, "A1": A[:, 0], "A2": A[:, 1], "Y": y, "w": w})
    o = [(A == a).all(1) for a in (1, 0)]; q = o[int(y[o[0]].sum() > y[o[1]].sum())]
    r = dict(cell=c["name"], i=i, m=[int(v.sum()) for v in o]); ww, yy = w[q], y[q]
    r["k"] = [ww.sum()**2 / (ww**2).sum(), yy.sum(), (ww * yy).sum() * ww.sum() / (ww**2).sum(), (ww * yy).sum()**2 / (ww**2 * yy).sum()]
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        try:
            res = LTMLE({"always": (1, 1), "never": (0, 0)}, reference="never", outcome_learner=GLM(), pseudo_learner=GLM(), treatment_learner=DummyClassifier(strategy="prior"),
                        n_folds=1, simultaneous=False, random_state=i).fit(f, outcome="Y", treatment=["A1", "A2"], baseline=names, time_varying=[[], []], weights="w")
            for key, nm, t in (("lev", "ey_regimen[always]", TRUTH), ("ate", [k for k in res.estimates if "vs" in k][0], 0.)):
                e = res.estimates[nm]; r[key] = [e.psi - t, e.std_error, *[b - t for b in e.ci]]; r["row"] = f"{e.support.label}/{e.support.row}"
        except Exception as x: r["fail"] = f"{type(x).__name__}: {x}"[:300]
    return r
if __name__ == "__main__":
    law.one = one; cells = [dict(name=f"weights-n8000-d{p}", K=2, n=8000, p=p) for p in (1, 8)]
    for c in cells:
        k = np.mean([one((c, i))["k"] for i in range(40)], 0); print(c["name"], f"rows Kish {k[0]:.0f}, events {k[1]:.0f}, plan E {k[2]:.0f} d/4E {c['p']/4/k[2]:.4f}, Kish of events {k[3]:.0f} d/4K {c['p']/4/k[3]:.4f}, d/rows {c['p']/k[0]:.4f}", flush=True)
    law.run(cells, int(sys.argv[2]), sys.argv[1], workers=2)
