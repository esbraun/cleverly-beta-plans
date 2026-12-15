"""P04: AdaptiveTMLEResult surface (A11-A17, C2 path agreement, C7).

    OPENBLAS_NUM_THREADS=1 python p04_atmle_surface.py
"""
import os, pickle, tempfile, traceback, warnings
import numpy as np, pandas as pd
from sklearn.linear_model import LinearRegression, LogisticRegression
import cleverly
from cleverly import (AdaptiveTMLEMethod, CausalStudy, CrossFitting, ModelSpec, TrialATE,
                      TrialWithExternalData)

warnings.simplefilter("ignore")
rng = np.random.default_rng(0)
n = 400
s = rng.binomial(1, 0.5, n); w1, w2 = rng.normal(size=n), rng.normal(size=n)
a = np.where(s == 1, rng.binomial(1, 0.5, n), rng.binomial(1, 0.3, n))
y = 1.0 + a + w1 + 0.5 * (1 - s) * (1 + a) + rng.normal(size=n)
frame = pd.DataFrame({"Y": y, "A": a, "W1": w1, "W2": w2, "S": s})


def fit(f=frame, pop="trial", **kw):
    m = AdaptiveTMLEMethod(models=ModelSpec(outcome_learner=LinearRegression(),
                                            treatment_learner=LogisticRegression()),
                           cross_fitting=CrossFitting(n_folds=3, learner_folds=3), **kw)
    d = TrialWithExternalData(outcome="Y", treatment="A", adjustment=("W1", "W2"), source="S")
    return CausalStudy(f, design=d).identify(TrialATE(population=pop)).estimate(method=m, random_state=1)


def attempt(name, fn):
    try:
        out = fn()
        print(f"[{name}] ok: {str(out)[:200]!s}".replace("\n", " | "))
        return out
    except Exception as e:  # noqa: BLE001
        tb = traceback.extract_tb(e.__traceback__)[-1]
        print(f"[{name}] {type(e).__name__}: {str(e)[:200]} @ {tb.filename.split('src/')[-1]}:{tb.lineno}".replace("\n", " | "))


r = fit()
r2 = fit()
print("bit-for-bit repeat:", r.estimate.psi == r2.estimate.psi, r.estimate.std_error == r2.estimate.std_error)
perm = frame.sample(frac=1.0, random_state=5)
r3 = fit(perm)
print("row permutation (drawn folds) psi diff:", r3.estimate.psi - r.estimate.psi)
cols = frame[["S", "W2", "Y", "W1", "A"]]
print("column order psi diff:", fit(cols).estimate.psi - r.estimate.psi)
y_shift = frame.assign(Y=frame.Y * 3 + 10)
print("outcome affine (psi*3 expected):", fit(y_shift).estimate.psi / r.estimate.psi)
for name in ("estimate", "estimates", "inference_status", "n", "keys", "values", "items", "folds",
             "working_models", "fitted_learners", "influence_curves", "replayability", "sensitivity",
             "diagnostics"):
    attempt(name, lambda name=name: getattr(r, name)() if callable(getattr(r, name)) and name in ("keys", "values", "items") else getattr(r, name))
attempt("psi()", lambda: r.psi())
attempt("covariance()", lambda: r.covariance())
attempt("contrast", lambda: r.contrast(list(r.keys())[0], list(r.keys())[0]))
attempt("ratio", lambda: r.ratio(list(r.keys())[0], list(r.keys())[0]))
attempt("summary", lambda: str(r.summary()))
attempt("summary long", lambda: str(r.summary(detail="long")))
attempt("to_frame", lambda: r.to_frame().T)
for rep in ("support_report", "score_report", "nuisance_report", "corrections_report"):
    attempt(rep, lambda rep=rep: getattr(r, rep)())
attempt("assess", lambda: r.assess())
attempt("validate", lambda: r.validate())
attempt("diagnostics.capabilities", lambda: r.diagnostics.capabilities)
attempt("sensitivity.capabilities", lambda: r.sensitivity.capabilities)
attempt("score_equations(tolerance=)", lambda: r.diagnostics.score_equations(tolerance=1e-3))
attempt("score_equations()", lambda: r.diagnostics.score_equations())
attempt("truncation_curve", lambda: r.diagnostics.truncation_curve())
attempt("plot", lambda: r.plot())
attempt("e_value", lambda: r.sensitivity.e_value())
attempt("refute", lambda: r.refute())
with tempfile.TemporaryDirectory() as d:
    p = os.path.join(d, "r.cleverly")
    attempt("save", lambda: r.save(p))
    back = attempt("load", lambda: cleverly.load(p))
    if back is not None:
        print("round trip psi/se equal:", back.estimate.psi == r.estimate.psi, back.estimate.std_error == r.estimate.std_error,
              str(back.summary()) == str(r.summary()))
attempt("pickle", lambda: pickle.loads(pickle.dumps(r)).estimate.psi == r.estimate.psi)
# folds stratified by S
folds = r.folds
fa = np.asarray(getattr(folds, "assignment", getattr(folds, "fold_of", None)) if folds is not None else None)
print("folds object:", type(folds).__name__, [a for a in dir(folds) if not a.startswith("_")][:12])
attempt("keep_learners=True equal", lambda: fit(keep_learners=True).estimate.psi == r.estimate.psi)
import matplotlib.pyplot as plt
print("open figures at end:", plt.get_fignums())
