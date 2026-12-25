"""Intervals of LTMLE working-model coefficients when the cumulative bound clips.

python clip.py SRC LAWS OUT DESIGN BOUND J SIZE SEEDS START
SIZE 1 gives independent rows (J rows, no id=); SIZE 40 gives J clusters of 40.
The model has one dummy per plan beside W terms, equal weights: the coefficient of `always` is
exactly the always-minus-never contrast, whose interval the same bound withholds.
"""
import os, sys, warnings
for v in ("OMP", "OPENBLAS"): os.environ[v + "_NUM_THREADS"] = "1"
src, laws, out, design, bound, J, size, seeds, start = sys.argv[1:]
sys.path[:0] = [src, laws]
from concurrent.futures import ProcessPoolExecutor
import numpy as np, pandas as pd
from cleverly.msm import MSM
import cleverly
from tests.studies import few_cluster_longitudinal_designs as D, clustered_panel_laws as law
J, size, seeds, start = int(J), int(size), int(seeds), int(start)
law.CLUSTER_SIZE = size
d = law.DESIGNS_BY_NAME[design]
regs = [r for r in law.regimens(d) if r.name in ("never", "always", "first")]
b = bound if bound == "auto" else (float(bound), 1.0)
names = [r.name for r in regs]
def X(l, h, w):
    n = len(w); o = [np.ones(n)] + [np.full(n, float(str(l) == k)) for k in names[1:]]
    return np.column_stack([*o, w.W1, w.W1**2])
terms = ("1", *names[1:], "W1", "W12")
def est(msm):
    e = D.subject(d, J, "ltmle_in_sample", "estimated", reference=None if msm else "never", g_bounds=b,
                  **({"msm": MSM(design=X, terms=terms, design_kind="known")} if msm else {}))
    e.regimens = {r.name: D.plan(d, r) for r in regs}; return e
def one(s):
    c = dict(law.columns(d)); y = c.pop("outcome"); fr = law.draw(d, J, "equal40", 70000 + s)
    kw = {"id": law.ID} if size > 1 else {}
    if size == 1: fr = fr.drop(columns=law.ID)
    rows = []
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        try: r = est(True).fit(fr, outcome=y, **c, **kw)
        except Exception as e: return [dict(s=s, term="lost:" + type(e).__name__)]
    share = max(r._max_truncated(f)[0] for f in r.repeats[0].msm_fits[0].fits) if r.repeats[0].msm_fits else np.nan
    warned = any("Positivity" in x.category.__name__ for x in w)
    for t in terms[1:]:
        q = r[f"msm_regimen[{t}]"]; st = q.inference
        try: q.std_error; ok = True
        except Exception: ok = False
        rows.append(dict(s=s, term=t, psi=q.psi, status=st, support=q.support.label, share=share, warned=warned,
            se=q.std_error if ok else np.nan, lo=q.ci[0] if ok else np.nan, hi=q.ci[1] if ok else np.nan))
    if s % 10 == 0:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore"); m = est(False).fit(fr, outcome=y, **c, **kw)
        for k, q in m.estimates.items():
            if " vs never" in k: rows.append(dict(s=s, term="mean:" + k, psi=q.psi, status=q.inference, se=q.plugin_std_error))
    return rows
if __name__ == "__main__":
    print(cleverly.__file__)
    with ProcessPoolExecutor(4) as x: R = pd.DataFrame([q for z in x.map(one, range(start, start + seeds), chunksize=2) for q in z])
    R.to_csv(out, index=False)
    t0 = law.truths(d, regs[0]); key = next(iter(t0))
    tr = {r.name: law.truths(d, r)[key] - t0[key] for r in regs[1:]}
    tr |= {"mean:" + k: 0 for k in R.term if False}
    print(design, bound, "J", J, "size", size, "clipped share %.2f" % R.share.mean(), "warned %.2f" % R.warned.mean())
    for t, g in R.groupby("term"):
        g = g if t.startswith(("mean","lost")) else g.dropna(subset=["lo"])
        if t.startswith(("mean", "lost")): print(t, len(g), g.status.value_counts().to_dict() if "status" in g else ""); continue
        a = g.psi.mean(); T = tr.get(t)
        cov = lambda v: ((g.lo <= v) & (g.hi >= v)).mean() if v is not None else np.nan
        print(f"{t:7s} n={len(g)} cover_own_mean={cov(a):.3f} cover_truth={cov(T):.3f} rmsSE/SD={np.sqrt((g.se**2).mean())/g.psi.std():.3f} "
              f"bias/SD={(a-T)/g.psi.std() if T is not None else np.nan:.2f} {g.status.value_counts().to_dict()} {g.support.value_counts().to_dict()}")
