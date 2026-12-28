"""The prototype (X339-fix.patch) against the base: python prototype.py dump OUT, once per version, then python prototype.py diff BASE NEW

Needs the plan's evidence/hard.py on PYTHONPATH. "dump" fits 24 cases (in sample and stacked, 32 clusters) and stores every number, floor, reason,
status, label and the printed summary. "diff" says what moved.
"""
import pickle, sys, warnings; warnings.simplefilter("ignore")
import numpy as np, hard
from hard import *
from cleverly.effect_modification import EffectModification
def b1(b):
    def x(a, w):
        v = np.asarray(w["V"], float); s = np.asarray(w["S"], float); return np.column_stack([np.ones_like(v), np.full_like(v, float(a)), v, v + b * s])
    return x
def onearm(b):
    def x(a, w):
        v = np.asarray(w["V"], float); s = np.asarray(w["S"], float); return np.column_stack([np.ones_like(v), np.full_like(v, float(a)), v, -v if a else v + b * s])
    return x
def by_arm(a, w): return np.full(len(w["V"]), 1. + float(a))
def msm(x=X, link="logit", **k): return dict(msm=MSM(design=x, terms=("1", "a", "V", "aV"), design_kind="known", link=link, **k))
def curve(scale): return dict(effect_modification=EffectModification(Linear(["V"]), Modifiers(["V"]), scale))
W1 = dict(weights=h, weights_kind="known"); W2 = dict(weights=by_arm, weights_kind="known")
CASES = {"row": ("row", msm()), "row log": ("row", msm(link="log")), "row cate": ("row", curve("difference")), "row crr": ("row", curve("log_ratio")),
         "site": ("site", msm()), "site cate": ("site", curve("difference")), "weights row": ("row", msm(**W1)), "weights arm": ("row", msm(**W2)),
         "B1 1e-2": ("row", msm(b1(1e-2))), "B1 3e-5": ("row", msm(b1(3e-5))), "B1 one arm 1e-7": ("row", msm(onearm(1e-7))), "in6": ("in6", msm()),
         "plain ate": ("row", None)}
def dump(out):
    R = {}
    for nm, (level, kw) in CASES.items():
        for stacked in (False, True):
            d = hard.make(np.random.default_rng([339, 5]), 32, level); d["S"] = np.where(d.id % 2, 1., -1.)
            f = TMLE(outcome_learner=GLM(), treatment_learner=GLM(), estimands=("ate", "att") if kw is None else None, random_state=1, cross_fit=stacked, **({"n_folds": 5} if stacked else {}), **(kw or {})).fit(d, outcome="Y", treatment="A", covariates=["W", "V", "S"], id="id").single()
            R[nm, stacked] = {k: dict(num=(e.psi, e.std_error, *e.ci, e.pvalue, e.reference_df) if hasattr(e, "pvalue") else (e.psi, e.std_error, *e.ci, e.reference_df), floor=f.estimand_floors.get(k), why=f.estimand_floor_reasons.get(k), status=e.inference, label=e.support.label) for k, e in f.estimates.items()}, f.summary() if isinstance(f.summary(), str) else str(f.summary())
    pickle.dump(R, open(out, "wb"))
def diff(a, b):
    a, b = (pickle.load(open(p, "rb")) for p in (a, b)); moved = 0
    for k in a:
        for e in a[k][0]:
            x, y = a[k][0][e], b[k][0][e]; same = x["num"] == y["num"]; moved += not same
            print(f"{str(k):30s} {e:20s} numbers identical {same}  {x['status']} {x['floor']} {x['label']} -> {y['status']} {y['floor']} {y['why']} {y['label']}")
    print("coefficients with a changed number:", moved)
    k = ("site", False); print("\n--- notes of the summary of", k); [print(n, r[k][1][r[k][1].index("Notes"):][:700], "\n") for n, r in (("base", a), ("prototype", b))]
if __name__ == "__main__": dump(sys.argv[2]) if sys.argv[1] == "dump" else diff(*sys.argv[2:4])
