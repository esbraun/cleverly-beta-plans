"""Point-treatment working-model and projection coefficients of a covariate V: site-level or row-level.

python site.py SRC OUT FAMILY KIND LEVEL J REPS   (V has true effect 0; clusters of 40)
FAMILY in_sample|stacked ; KIND cate|crr|identity|logit|log|identity_w ; LEVEL site|row
"""
import os, sys, warnings
for v in ("OMP", "OPENBLAS"): os.environ[v + "_NUM_THREADS"] = "1"
src, out, fam, kind, level, J, reps = sys.argv[1:]; J, reps = int(J), int(reps)
sys.path.insert(0, src)
from concurrent.futures import ProcessPoolExecutor
import numpy as np, pandas as pd
from scipy.special import expit
from cleverly.estimators import TMLE
from cleverly.learners import GLM
from cleverly.bases import Linear, Modifiers
from cleverly.effect_modification import EffectModification
from cleverly.msm import MSM
def X(a, w):
    v = np.asarray(w["V"], float); a = float(a)
    return np.column_stack([np.ones_like(v), np.full_like(v, a), v, a * v])
def h(a, w): return np.exp(np.asarray(w["W"], float))
def one(s):
    warnings.simplefilter("ignore")
    g = np.random.default_rng([338, s]); m = 40; n = J * m; c = np.repeat(np.arange(J), m)
    W = g.normal(size=n); V = g.normal(size=J)[c] if level == "site" else g.normal(size=n)
    A = (g.random(n) < expit(.4 * W)).astype(int)
    u = (g.choice((-1., 1.), (J, 2)) * g.uniform(.5, 1, (J, 2)))[c, A]
    p = expit(-.4 + .4 * W + .5 * A); Y = (g.random(n) < p + .95 * u * np.minimum(p, 1 - p)).astype(int)
    d = pd.DataFrame(dict(Y=Y, A=A, W=W, V=V, id=c))
    if kind in ("cate", "crr"):
        kw = dict(effect_modification=EffectModification(Linear(["V"]), Modifiers(["V"]), "difference" if kind == "cate" else "log_ratio"))
    else:
        extra = dict(weights=h, weights_kind="known") if kind.endswith("_w") else {}
        kw = dict(estimands=None, msm=MSM(design=X, terms=("1", "a", "V", "aV"), design_kind="known", link=kind.split("_")[0], **extra))
    kw |= dict(cross_fit=False) if fam == "in_sample" else dict(cross_fit=True, n_folds=5)
    try: f = TMLE(outcome_learner=GLM(), treatment_learner=GLM(), random_state=1, simultaneous=False, **kw).fit(d, outcome="Y", treatment="A", covariates=["W", "V"], id="id").single()
    except Exception as e: return [("lost", type(e).__name__ + str(e)[:200]) + (np.nan,) * 5]
    r = []
    for k, e in f.estimates.items():
        if "V" not in k: continue
        try: r.append((k, e.inference, e.psi, e.std_error, *e.ci, e.support.label))
        except Exception: r.append((k, e.inference, e.psi, np.nan, np.nan, np.nan, e.support.label))
    return r
if __name__ == "__main__":
    with ProcessPoolExecutor(4) as x: D = pd.DataFrame([q for z in x.map(one, range(reps), chunksize=5) for q in z], columns="k st psi se lo hi lab".split())
    D.to_csv(out, index=False)
    for k, g in D.groupby("k"):
        if k == "lost": print("lost", len(g), g.st.iloc[0]); continue
        o = g.dropna(subset=["lo"])
        print(f"{fam:9s} {kind:10s} {level:4s} J={J:3d} {k:20s} n={len(g)} shown={len(o)} cover={((o.lo<=0)&(o.hi>=0)).mean():.3f} rmsSE/SD={np.sqrt((o.se**2).mean())/o.psi.std():.3f} {g.st.value_counts().to_dict()}")
