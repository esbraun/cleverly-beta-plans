"""P05: DR-TMLE refusals and edges: foldwise below three folds, one_step with a guard, a classifier or
ParametricOutcome in a regression slot, multi-arm equations, binary outcome, weights, missing outcome,
unknown guard, bivariate reduction, planned vs actual fits."""
import sys, warnings; sys.path.insert(0, __file__.rsplit("/", 1)[0])
warnings.simplefilter("ignore")
import numpy as np, pandas as pd
from scipy.special import expit
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly import CausalStudy, PointTreatment, ATE, DRTMLEMethod, CrossFitting, Targeting
from cleverly.datasets import make_linear_ate
COUNT = {"n": 0}
for cls in (LinearRegression, LogisticRegression):
    orig = cls.fit
    def wrapped(self, *a, _o=orig, **k):
        COUNT["n"] += 1; return _o(self, *a, **k)
    cls.fit = wrapped
def DR(**kw):
    o = dict(reduced_outcome_learner=LinearRegression(), reduced_mechanism_residual_learner=LinearRegression(),
             reduced_treatment_learner=LogisticRegression(max_iter=1000)); o.update(kw); return DRTMLEMethod(**o)
L = dict(outcome_learner=LinearRegression(), treatment_learner=LogisticRegression(max_iter=1000))
frame, truth = make_linear_ate(800, seed=4); ADJ = ("W1", "W2", "W3", "W4")
st = CausalStudy(frame, design=PointTreatment(outcome="Y", treatment="A", adjustment=ADJ))
QB = (float(frame.Y.min()) - 1, float(frame.Y.max()) + 1)
def attempt(label, study, method, **kw):
    COUNT["n"] = 0
    try:
        m = method()
        r = study.estimate(ATE() if "est" not in kw else kw.pop("est"), method=m, random_state=0, **{**L, **kw})
        print(f"{label} -> OK {list(r.estimates)[:3]} psi={r[list(r.estimates)[0]].psi:.4f} fits={COUNT['n']}"); return r
    except Exception as ex:
        print(f"{label} -> {type(ex).__name__} after {COUNT['n']} fits: {str(ex)[:260]}")
attempt("foldwise, 2 folds", st, lambda: DR(), n_folds=2, q_bounds=QB)
attempt("pooled, 2 folds", st, lambda: DR(reduced_crossfit="pooled"), n_folds=2, q_bounds=QB)
attempt("one_step + guard (cross-fit)", st, lambda: DR(targeting=Targeting(algorithm="one_step", q_bounds=QB)), n_folds=5)
attempt("one_step + guard (in sample)", st, lambda: DR(targeting=Targeting(algorithm="one_step")), cross_fit=False)
attempt("classifier in reduced_outcome slot", st, lambda: DR(reduced_outcome_learner=LogisticRegression()), cross_fit=False)
attempt("classifier in mechanism-residual slot", st, lambda: DR(reduced_mechanism_residual_learner=LogisticRegression()), cross_fit=False)
attempt("regressor in reduced_treatment slot", st, lambda: DR(reduced_treatment_learner=LinearRegression()), cross_fit=False)
attempt("None slots, classifier outcome learner fallback", st, lambda: DRTMLEMethod(), cross_fit=False)
attempt("unknown guard", st, lambda: DR(guard=("Z",)), cross_fit=False)
attempt("guard string 'Qg'", st, lambda: DR(guard="Qg"), cross_fit=False)
attempt("bivariate", st, lambda: DR(reduction="bivariate"), cross_fit=False)
attempt("update_order benkeser", st, lambda: DR(update_order="benkeser"), cross_fit=False)
# multi-arm
rng = np.random.default_rng(5); n = 900; W = rng.normal(size=(n, 3))
P = np.column_stack([np.ones(n), np.exp(0.5 * W[:, 0]), np.exp(-0.5 * W[:, 1])]); P /= P.sum(1, keepdims=True)
A = np.array([rng.choice(3, p=p) for p in P]); Y = A + W[:, 0] + rng.normal(size=n)
mf = pd.DataFrame(W, columns=["W1", "W2", "W3"]); mf["A"] = A; mf["Y"] = Y
mst = CausalStudy(mf, design=PointTreatment(outcome="Y", treatment="A", adjustment=("W1", "W2", "W3")))
r = attempt("three arms", mst, lambda: DR(), cross_fit=False)
if r is not None:
    print("   estimates", {k: round(v.psi, 4) for k, v in r.estimates.items()}, "score", r.diagnostics.score_equations())
# binary outcome
bf = frame.copy(); bf["Y"] = (bf.Y > bf.Y.median()).astype(float)
bst = CausalStudy(bf, design=PointTreatment(outcome="Y", treatment="A", adjustment=ADJ))
r = attempt("binary outcome LR outcome", bst, lambda: DR(), cross_fit=False, outcome_learner=LogisticRegression(max_iter=1000))
# weights
wf = frame.copy(); wf["w"] = np.random.default_rng(1).uniform(0.5, 2, len(wf))
wst = CausalStudy(wf, design=PointTreatment(outcome="Y", treatment="A", adjustment=ADJ, weights="w"))
attempt("weights", wst, lambda: DR(), cross_fit=False)
# missing outcome
mo = frame.copy(); mo.loc[np.random.default_rng(2).uniform(size=len(mo)) < 0.15, "Y"] = np.nan
mo["R"] = mo.Y.notna().astype(int)
most = CausalStudy(mo, design=PointTreatment(outcome="Y", treatment="A", adjustment=ADJ, missingness="R"))
attempt("missing outcome, in sample", most, lambda: DR(), cross_fit=False, missingness_learner=LogisticRegression(max_iter=1000))
attempt("missing outcome, cross-fit", most, lambda: DR(), n_folds=5, q_bounds=QB, missingness_learner=LogisticRegression(max_iter=1000))
# planned vs actual
for label, kw in (("in sample", dict(cross_fit=False)), ("foldwise 5", dict(n_folds=5, q_bounds=QB)), ("pooled 5", dict(n_folds=5, q_bounds=QB))):
    m = DR(reduced_crossfit="pooled") if "pooled" in label else DR()
    plan = st.planned_fits(ATE(), m, random_state=0, **L, **kw)
    COUNT["n"] = 0; r = st.estimate(ATE(), method=m, random_state=0, **L, **kw)
    red = r.repeats[0].fluctuations["mean"].reduction
    print(f"plan {label}: {plan} min {plan.min_fits}; actual {COUNT['n']}; rounds {red.rounds} exit {red.exit_reason}")
