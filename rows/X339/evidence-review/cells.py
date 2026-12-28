"""Coverage of the null coefficients of V on the unchanged library, by what checks C and D read: python cells.py DESIGN FAMILY KIND J REPS [FIRST]

Needs the plan's evidence/hard.py on PYTHONPATH. Clusters of 40 rows. DESIGN is one of
  mostly<e>  V = +1 in half of the sites and -1 in the rest, and a share e of the rows holds the other value
  onesite    the same V with noise of size .01 in one cluster only (the report's M1)
  row        V normal by row, the study's kind of covariate
  quad       terms (1, a, W, W squared) with a normal V in place of W      (msm only)
  two        terms (1, a, V, V2), two normal covariates                    (msm only)
  arm<b>     terms (1, a, U, aU), U = V + b a S with S a site sign         (msm only; the report's M2 at b = .1)
For each coefficient of V it prints the intervals that main shows as influence_curve, their coverage of 0 and its Monte Carlo SE,
split at a share of .75, and the share of draws on which C fires.
"""
import os, sys, types, warnings
for v in ("OMP", "OPENBLAS"): os.environ[v + "_NUM_THREADS"] = "1"
from concurrent.futures import ProcessPoolExecutor
import numpy as np, pandas as pd, hard
from cleverly.estimators import TMLE
from cleverly.learners import GLM
from cleverly.bases import Linear, Modifiers
from cleverly.effect_modification import EffectModification
from cleverly.msm import MSM
from cleverly.longitudinal import _estimand_kinds as L
S = types.SimpleNamespace
def one(a):
    warnings.simplefilter("ignore"); design, fam, kind, J, s = a
    d = hard.make(np.random.default_rng([339, s]), J, "row"); g = np.random.default_rng([33901, s]); n = len(d)
    site = g.permutation(np.where(np.arange(J) % 2, 1., -1.))[d.id]
    d["S"] = site; cov = ["W", "V"]
    if design.startswith("mostly"): d["V"] = site * np.where(g.random(n) < float(design[6:]), -1., 1.)
    if design == "onesite": d["V"] = site + .01 * (d.id == 0) * d.V
    if design == "two": d["V2"] = g.normal(size=n); cov.append("V2")
    if design.startswith("arm"): cov.append("S")
    def X(t, w):
        v = np.asarray(w["V"], float); o = np.ones_like(v); t = float(t)
        if design == "quad": return np.column_stack([o, t * o, v, v * v])
        if design == "two": return np.column_stack([o, t * o, v, np.asarray(w["V2"], float)])
        if design.startswith("arm"): v = v + float(design[3:]) * t * np.asarray(w["S"], float)
        return np.column_stack([o, t * o, v, t * v])
    if kind in ("cate", "crr"): kw = dict(effect_modification=EffectModification(Linear(["V"]), Modifiers(["V"]), "difference" if kind == "cate" else "log_ratio"))
    else: kw = dict(msm=MSM(design=X, terms=("1", "a", "V", "V_2"), design_kind="known", link=kind))
    kw |= dict(cross_fit=False) if fam == "in_sample" else dict(cross_fit=True, n_folds=5)
    f = TMLE(outcome_learner=GLM(), treatment_learner=GLM(), estimands=None, simultaneous=False, random_state=1, **kw).fit(d, outcome="Y", treatment="A", covariates=cov, id="id").single()
    if kind in ("cate", "crr"): m = np.stack([np.ones(n), d.V.to_numpy()], 1)[:, None]
    else: m = np.stack([X(0, d), X(1, d)], 1)
    mod = S(design=m, weights=np.ones(m.shape[:2])); ns = S(weights=np.ones(n), cluster=d.id.to_numpy())
    c = L._between_cluster_term(m, ns); sh = L._cluster_shares(mod, ns); out = []
    for j, (k, e) in enumerate(f.estimates.items()):
        if "V" not in k: continue
        ok = e.inference == "influence_curve"; lo, hi = e.ci if ok else (np.nan, np.nan)
        out.append((k, ok, lo <= 0 <= hi, c, sh[j], e.support.label))
    return out
if __name__ == "__main__":
    design, fam, kind, J, reps = sys.argv[1:6]; first = int(sys.argv[6]) if len(sys.argv) > 6 else 0
    with ProcessPoolExecutor(3) as x: D = pd.DataFrame([q for z in x.map(one, [(design, fam, kind, int(J), s) for s in range(first, first + int(reps))], chunksize=10) for q in z], columns="k ok hit c s label".split())
    def cell(q): return f"{q.hit.mean():.3f} ({np.sqrt(q.hit.mean() * (1 - q.hit.mean()) / len(q)):.3f}, {len(q)})" if len(q) else "none"
    for k, g in D.groupby("k"):
        o = g[g.ok]
        print(f"{design:11s} {fam:9s} {kind:5s} {J:>3s} {k:20s} C fires {g.c.mean():.3f}  influence_curve: all {cell(o)}  D>=.75 {cell(o[o.s >= .75])}  D<.75 {cell(o[o.s < .75])}  median D {g.s.median():.3f}  labels {set(o.label)}", flush=True)
