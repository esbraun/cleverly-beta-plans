"""The challenge's law for B2 on real fits, against the same law with a share of 1 and against the ATE: python rare_site.py REPS [fixed]

30 clusters of 400 rows, in sample. Each site is rare with probability q and then has the treatment effect e times the sign of the modifier.
  "V .52"   |V| is 1 in half of the clusters and .52 in the others: the CATE slope has share .752
  "V 1"     |V| is 1 everywhere: the slope has share 1
  "ATE"     the same rare sites with effect e for every row, read through the ordinary ATE (support row T11)
With "fixed" the number of events in each cell of 100 rows is its expected number, as in the challenge. Otherwise each row is drawn on its own.
"""
import os, sys, warnings
for v in ("OMP", "OPENBLAS"): os.environ[v + "_NUM_THREADS"] = "1"
from concurrent.futures import ProcessPoolExecutor
import numpy as np, pandas as pd
from cleverly.estimators import TMLE
from cleverly.learners import GLM
from cleverly.bases import Linear, Modifiers
from cleverly.effect_modification import EffectModification
J, M = 30, 400
def one(a):
    warnings.simplefilter("ignore"); arm, q, e, s, fixed = a
    g = np.random.default_rng([33902, s]); c = np.repeat(np.arange(J), M)
    size = np.where(np.arange(J) % 2, 1., .52 if arm == "V .52" else 1.)
    sign = np.tile([1., 1., -1., -1.], J * M // 4); A = np.tile([0, 1, 0, 1], J * M // 4)
    rare = g.random(J) < q; alt = np.where(np.arange(J) // 2 % 2, 1., -1.)
    slope = np.where(rare, e, .01 * alt)[c] * (1. if arm == "ATE" else sign)
    p = .5 + A * slope; Y = (g.random(J * M) < p).astype(int)
    if fixed: Y = (np.repeat(np.tile(np.arange(M // 4), J), 4) + .5 < p * (M // 4)).astype(int)
    V = size[c] * sign
    d = pd.DataFrame(dict(Y=Y, A=A, V=V, id=c)); k = dict(outcome_learner=GLM(), treatment_learner=GLM(), simultaneous=False, random_state=1, cross_fit=False)
    if arm == "ATE":
        f = TMLE(estimands=("ate",), **k).fit(d, outcome="Y", treatment="A", covariates=["V"], id="id").single(); est = f.estimates["ate"]; truth = q * e
    else:
        f = TMLE(estimands=None, effect_modification=EffectModification(Linear(["V"]), Modifiers(["V"]), "difference"), **k).fit(d, outcome="Y", treatment="A", covariates=["V"], id="id").single()
        est = f.estimates["cate_projection[V]"]; truth = q * e * np.mean(size) / np.mean(size ** 2)
    if est.inference != "influence_curve": return arm, False, False, not rare.any(), est.inference, est.support.label
    lo, hi = est.ci; return arm, True, lo <= truth <= hi, not rare.any(), est.inference, est.support.label
if __name__ == "__main__":
    reps = int(sys.argv[1]); fixed = "fixed" in sys.argv
    for q, e in ((.02, .45), (.1, .45), (.5, .3)):
        for arm in ("V .52", "V 1", "ATE"):
            with ProcessPoolExecutor(3) as x: r = list(x.map(one, [(arm, q, e, s, fixed) for s in range(reps)], chunksize=10))
            sh = [t for t in r if t[1]]; p = np.mean([t[2] for t in sh])
            print(f"{'fixed totals' if fixed else 'drawn rows'} rare {q} effect {e} {arm:6s} shown {len(sh)}/{reps} coverage {p:.3f} ({np.sqrt(p*(1-p)/len(sh)):.3f})  no rare site {np.mean([t[3] for t in r]):.3f}  {set((t[4], t[5]) for t in r)}", flush=True)
