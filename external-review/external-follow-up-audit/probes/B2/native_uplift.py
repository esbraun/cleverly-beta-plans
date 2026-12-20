"""B2 deterministic interface comparisons on a single seeded marketing sample."""
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import warnings
import psutil

for key in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS",
            "BLIS_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[key] = "1"
os.environ["MPLBACKEND"] = "Agg"
if psutil.virtual_memory().available < 3 * 2**30:
    raise SystemExit("Insufficient shared headroom")
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from catboost import CatBoostClassifier, CatBoostRegressor
import cleverly as cl
from cleverly.estimators import TMLE
from cleverly.interventions import Static, NaturalCourse
from cleverly.interventions.learned import realized_arms

def check(name, call):
    try:
        with warnings.catch_warnings(record=True) as ws:
            result = call()
        print(name, str(result)[:600], "warnings", sorted({str(w.message)[:105] for w in ws}))
        return result
    except Exception as exc:
        print(name, type(exc).__name__, str(exc)[:440])

def replay(result):
    with TemporaryDirectory(dir=Path(__file__).resolve().parents[2] / "runs" / "B2") as tmp:
        path = Path(tmp) / "result"
        result.save(path)
        other = cl.load(path)
        pd.testing.assert_frame_equal(result.to_frame(), other.to_frame(), check_exact=True)
        return other

def plot(fit):
    try:
        from cleverly import plotting
        return plotting.notes(plotting.forest(fit))
    finally:
        plt.close("all")

seed = 119
rng = np.random.default_rng(seed)
n = 600
x = rng.uniform(-1, 1, n)
a = rng.integers(3, size=n)
frame = pd.DataFrame(dict(x=x, a=a, email=rng.integers(2, size=n),
                          sms=rng.integers(2, size=n), w=rng.normal(size=n),
                          y=a*(.4+x) + np.clip(rng.standard_t(3,n), -20, 20)),
                     index=100+rng.permutation(n))
before = frame.copy(deep=True)
params = dict(iterations=12, depth=4, thread_count=1, allow_writing_files=False,
              verbose=False, random_seed=seed)
models = dict(outcome_learner=CatBoostRegressor(**params),
              treatment_learner=CatBoostClassifier(**params))
bounds = (-22., 23.)
opts = dict(**models, n_folds=3, q_bounds=bounds, random_state=seed, n_jobs=1)
study = cl.CausalStudy(frame, design=cl.PointTreatment(
    outcome="y", treatment="a", adjustment=("x", "w")))
print("Population ATEs .4, .8. Independent email and sms both zero.")
args = dict(estimator=TMLE(**opts), covariates=["x","w"], outcome="y")
names = ["a", "email", "sms"]
def rank(order=names, **kw):
    return cl.rank_exposures(frame, candidates=order, **args, **kw)
def table(r):
    return r.to_frame().sort_values(["candidate","parameter"]).reset_index(drop=True)
def compare(r, other):
    t, u = table(r), table(other)
    print("expect same numeric rows, max abs diff", (t.select_dtypes("number") -
          u.select_dtypes("number")).abs().max().to_dict())
    print("adjustments", list(u.adjustment_set))
    print("adjusted p (original, comparison)", list(zip(t.p_value_adjusted, u.p_value_adjusted)))
    pd.testing.assert_frame_equal(t, u, check_exact=True)
    return True

check("plan, expect 18", lambda: cl.rank_exposures_plan(frame, candidates=names, **args))
r = rank()
print("expect experimental", r.adjustment_support, r.to_frame().to_string(index=False))
print(r.summary())
check("drop fits", lambda: compare(r, rank(keep_fits=False)))
check("reverse candidates", lambda: compare(r, rank(names[::-1])))
check("fixed adjustments, reverse", lambda: compare(rank(adjust_for_other_candidates=False),
    rank(names[::-1], adjust_for_other_candidates=False)))
def locked(order):
    return cl.rank_exposures(frame, candidates=order, **dict(args, covariates=["x","w",*names]))
check("same named adjustment order, reverse", lambda: compare(locked(names), locked(names[::-1])))
direct = study.identify(cl.ATE(reference=0)).estimate(**opts)
plain = rank(adjust_for_other_candidates=False)
check("native arm vs direct, expect True", lambda: np.allclose(
    plain.fits["a"].to_frame().psi, direct.to_frame().psi, rtol=0, atol=1e-12))
check("swapped pair control, expect False", lambda: np.allclose(
    plain.fits["a"].to_frame().psi, direct.to_frame().psi[::-1]))
check("validate", lambda: r.validate().summary())
check("assess", lambda: r.assess().summary())
check("plot", lambda: plot(r.fits["a"]))
check("saved candidate", lambda: replay(r.fits["a"]))
check("candidate sensitivity", lambda: r.fits["a"].sensitivity.omitted_confounding(
    "ate[2.0 vs 0.0]", cf_y=0., cf_d=0.))
check("candidate refute (smoke only)", lambda: r.fits["a"].diagnostics.refute(
    estimand="ate[2.0 vs 0.0]", n_replicates=3, random_state=seed).summary())

method = cl.TMLEMethod(models=cl.ModelSpec(**models), targeting=cl.Targeting(q_bounds=bounds),
    cross_fitting=cl.CrossFitting(n_folds=3,fold_evaluation=True))
def policy(target):
    return study.identify(target).estimate(method=method, random_state=seed)
rule = policy(cl.LearnedRuleValue())
codes = realized_arms(rule.nuisance.regimes)
print("expected arms 0/1/2", rule.extra["learned_rule"].arms, np.bincount(codes))
print("held-out means under assigned action, oracle best, align-broken control",
      np.mean(codes*(.4+x)), np.mean(2*np.maximum(0,.4+x)), np.mean(codes[::-1]*(.4+x)))
print("population optimal .98, learned rule may do worse", rule.to_frame().to_string(index=False))
check("learned summary", rule.summary)
check("learned plot", lambda: plot(rule))
check("saved rule, expect True", lambda: np.array_equal(
    codes, realized_arms(replay(rule).nuisance.regimes)))
check("learned sensitivity zero", lambda: rule.sensitivity.omitted_confounding(cf_y=0., cf_d=0.))
check("learned refute (smoke only)", lambda: rule.diagnostics.refute(
    estimand=rule.to_frame().estimand.iloc[0], n_replicates=3, random_state=seed).summary())
check("learned refute without placebo (smoke only)", lambda: rule.diagnostics.refute(
    estimand=rule.to_frame().estimand.iloc[0], tests=("random_common_cause","subset"),
    n_replicates=3, random_state=seed).summary())
def contrast(plans):
    r = policy(cl.LearnedRuleContrast(against=plans))
    print(r.to_frame().to_string(index=False))
    print("same assignments", np.array_equal(codes,realized_arms(r.nuisance.regimes)))
    v = r.to_frame().psi.to_numpy()
    print("expected differences learned minus comparator", v[0]-v[1:1+len(plans)])
    return r
check("fixed 0 and 2", lambda: contrast((Static(0),Static(2))))
check("current practice, observed mean "+str(frame.y.mean()),lambda: contrast((NaturalCourse(),)))
pd.testing.assert_frame_equal(before, frame, check_exact=True)
print("input unchanged")
