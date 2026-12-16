"""X166 p03: every documented refusal of the three baselines: error type, reason code, and
whether any learner was fitted before it (a counting GLM)."""
import sys, os, warnings
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np
import cleverly
from cleverly.learners import GLM
from cleverly.longitudinal import SequentialGComputation, SequentialIPW, ParametricGFormula
from _common import COLS, REG, frame

CALLS = [0]
class CountingGLM(GLM):
    def fit(self, *a, **k):
        CALLS[0] += 1
        return super().fit(*a, **k)

data, _ = frame(600, 0)
cont = data.assign(Yc=data["Y"] + np.random.default_rng(0).normal(size=len(data)))
CL = dict(COLS, outcome="Yc")

def run(label, make, d=data, cols=COLS, **fitkw):
    CALLS[0] = 0
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            make().fit(d, **cols, **fitkw)
        print(f"{label:58s} FITTED (no refusal)  fits={CALLS[0]}")
    except Exception as e:  # noqa: BLE001
        code = getattr(e, "code", None) or getattr(getattr(e, "refusal", None), "reason", None) or getattr(e, "reason", None)
        print(f"{label:58s} {type(e).__name__:28s} code={code} fits_before={CALLS[0]} | {str(e)[:150]}")

L = dict(outcome_learner=CountingGLM(), treatment_learner=CountingGLM(), censoring_learner=CountingGLM())
LI = dict(treatment_learner=CountingGLM(), censoring_learner=CountingGLM())
G = lambda **k: SequentialGComputation(REG, reference="never", **{**L, **k})
I = lambda **k: SequentialIPW(REG, reference="never", **{**LI, **k})
F = lambda **k: ParametricGFormula(REG, reference="never", covariate_types={"L2": "normal"}, random_state=0, **{**L, **k})

for name, mk in (("gcomp", G), ("ipw", I), ("gformula", F)):
    print("==", name)
    run(f"{name} n_folds=2", lambda: mk(n_folds=2))
    run(f"{name} repeats=2", lambda: mk(repeats=2))
    run(f"{name} msm=", lambda: mk(msm="linear"))
    run(f"{name} ratio_trim=0.01", lambda: mk(ratio_trim=0.01))
    run(f"{name} hazard_pooling=pooled", lambda: mk(hazard_pooling="pooled"))
    run(f"{name} bootstrap_interval=bca", lambda: mk(n_bootstrap=20, bootstrap_interval="bca"))
    run(f"{name} variance=policy_weighted", lambda: mk(variance="policy_weighted"))
    run(f"{name} node_bounds=", lambda: mk(node_bounds={1: (0.01, 0.99)}))
    for kw in ("alpha", "max_iter", "tol"):
        run(f"{name} {kw}=", lambda: mk(**{kw: 0.5 if kw != "max_iter" else 5}))
    for kw in ("stopping", "step_bound", "step_search", "iterate"):
        run(f"{name} {kw}=", lambda: mk(**{kw: {"stopping": "score", "step_bound": 0.5, "step_search": True, "iterate": True}[kw]}))
    for kw in ("survival_model", "targeting", "isotonic", "cluster_variance", "max_memory_bytes"):
        run(f"{name} {kw}=", lambda: mk(**{kw: {"survival_model": "hazard", "targeting": "mean", "isotonic": True, "cluster_variance": "robust", "max_memory_bytes": 10**9}[kw]}))
    run(f"{name} continuous Y, binomial GLM, q_bounds=None", lambda: mk(outcome_learner=GLM(family="binomial")) if name != "ipw" else mk(), d=cont, cols=CL)
    run(f"{name} continuous Y, default learners", lambda: mk(**({"outcome_learner": None} if name != "ipw" else {})), d=cont, cols=CL)
run("ipw outcome_learner=", lambda: I(outcome_learner=CountingGLM()))
run("ipw pseudo_learner=", lambda: I(pseudo_learner=CountingGLM()))
run("gformula pseudo_learner=", lambda: F(pseudo_learner=CountingGLM()))
run("gformula hazard_learner= on end of study", lambda: F(hazard_learner=CountingGLM()))
run("gformula GLM(family=binomial) outcome", lambda: F(outcome_learner=GLM(family="binomial")))
run("gformula covariate_learner non-GLM, normal covariate", lambda: F(covariate_learner=__import__("sklearn.linear_model", fromlist=["x"]).LinearRegression()))
run("gformula L2 undeclared continuous", lambda: ParametricGFormula(REG, reference="never", **L))
run("gcomp g_bounds moves estimate?", lambda: G(g_bounds=(0.2, 1.0)))
