"""Batch 3 triggers."""
import csv, sys, warnings
sys.path.insert(0, ".")
import numpy as np, pandas as pd
from sklearn.linear_model import LinearRegression, LogisticRegression
import cleverly as cl
import tests.unit._capability_sweep_support as S
from tests.conftest import linear_in_sample as LIS
from cleverly.estimators import TMLE, CTMLE, DRTMLE
from cleverly.datasets import make_linear_ate, make_missing_outcome, make_longitudinal, make_binary_outcome
from cleverly.longitudinal import SequentialGComputation, SequentialIPW, ParametricGFormula, StructuralNestedMean
from cleverly.learners import GLM
warnings.simplefilter("ignore")
LR = lambda: LogisticRegression(max_iter=1000)
lin, _ = make_linear_ate(n=400, seed=2)
mis, _ = make_missing_outcome(n=400, seed=4)
binf, _ = make_binary_outcome(n=400, seed=17)
lf, _ = make_longitudinal(n=300, seed=0, censoring=False)
LROLES = dict(outcome="Y", treatment=["A1","A2"], baseline=["W1","W2"], time_varying=[[],["L2"]])
def SEQ(cls, *a, roles=LROLES, **kw):
    return cls({"always": 1, "never": 0}, *a, **kw).fit(lf, **roles)
def TP(**kw):
    from tests.unit import _two_phase_support as tpl
    return TMLE(**LIS(outcome_learner=LR(), sampling_learner=LR(), phase_one_learner=LinearRegression(), **kw)).fit(
        tpl.cohort(600, 5), outcome="Y", treatment="A", covariates=["W1","W2"], phase_two="C", phase_one=["W1","Y"])
def CC():
    from cleverly import ConditionalContrast, PointTreatment
    from cleverly.bases import Modifiers
    st = cl.CausalStudy(S._modifier_frame(), design=PointTreatment(outcome="Y", treatment="A", adjustment=("W1","W2")))
    return st.identify(ConditionalContrast(Modifiers(["W1","W2"]))).estimate(**S._logistic_two_fold())
def SNM(**kw):
    return StructuralNestedMean({"always":1,"never":0}, outcome_learner=GLM(family="binomial"), treatment_learner=GLM(family="binomial"), n_folds=2, random_state=0, **kw).fit(lf, **LROLES)
CASES = [
    (101, "api_redirection;different_estimand;implementation_gap;invalid_declaration", CC),
    (105, "api_redirection;implementation_gap;invalid_declaration", lambda: DRTMLE(**LIS(cross_fit=True, n_folds=2, missingness_learner=LR()), estimands=("ate",)).fit(mis, outcome="Y", treatment="A", delta="Delta")),
    (107, "implementation_gap;invalid_declaration", lambda: TP(repeats=2, cross_fit=True, n_folds=2)),
    (120, "invalid_declaration", lambda: __import__("cleverly.interventions", fromlist=["x"]).LearnedRule(loss="ep")),
    (133, "api_redirection", lambda: SEQ(SequentialGComputation, outcome_learner=GLM(family="binomial"), ratio_trim=0.01)),
    (134, "invalid_declaration", lambda: SEQ(SequentialGComputation, outcome_learner=GLM(family="binomial"), step_bound=0.1)),
    (136, "api_redirection", lambda: SNM(blip_features={1: ["L2"]}, reference="never").report() if False else SNM(blip_features={1: ["L2"]}).single()),
    (138, "invalid_declaration", lambda: SNM(blip_features={1: ["nope"]})),
    (139, "api_redirection", lambda: SEQ(ParametricGFormula, covariate_types={"L2": "normal"}, n_folds=2)),
    (140, "api_redirection", lambda: SEQ(ParametricGFormula, covariate_types={"L2": "normal"}, ratio_trim=0.01)),
    (141, "invalid_declaration", lambda: SEQ(ParametricGFormula, covariate_types={"L2": "normal"}, covariate_learner=LinearRegression())),
    (158, "inference_gap", lambda: S._exposure_ranking(TMLE(**LIS()), weights_estimated=True)),
    (174, "implementation_gap", lambda: S.fit_tmle_two_phase().__class__ and TP(replicates=None)),
    (285, "api_redirection", lambda: S._iptw().fit(lf, **LROLES)),
    (319, "implementation_gap", lambda: S.fit_dose_response()),
    (340, "implementation_gap", lambda: S.fit_clustered_adaptive()),
    (874, "implementation_gap", lambda: S._survival_study_fit(cl.CollaborativeTMLEMethod(selection_folds=2), n=300, mechanisms=False)),
    (1128, "implementation_gap", lambda: S.fit_ctmle_lasso().diagnostics.planned_refits()),
    (1151, "different_estimand", lambda: __import__("cleverly.estimators", fromlist=["x"]).logistic_plugin(S.fit_ctmle_lasso())),
    (1163, "api_redirection", lambda: S.fit_iptw_repeats().__class__ and T0().assess(arguments={"score_equations": {"tol": 1}})),
]
def T0(): return TMLE(**LIS()).fit(lin, outcome="Y", treatment="A").single()
def run(fn):
    try:
        out = fn(); return "no refusal", type(out).__name__
    except cl.CleverlyError as e:
        r = getattr(e, "refusal", None)
        return (r.reason.value if r is not None else "uncoded:" + type(e).__name__), str(e)[:240]
    except Exception as e:
        return "other:" + type(e).__name__, str(e)[:240]
if __name__ == "__main__":
    only = set(map(int, sys.argv[2:]))
    w = csv.writer(open(sys.argv[1], "w", newline="")); w.writerow(["line", "stated", "got", "status", "message"])
    for line, stated, fn in CASES:
        if only and line not in only: continue
        got, msg = run(fn); st = "pass" if got in stated.split(";") else "check"
        w.writerow([line, stated, got, st, msg]); print(line, got, st, msg[:220].replace("\n"," "), flush=True)
