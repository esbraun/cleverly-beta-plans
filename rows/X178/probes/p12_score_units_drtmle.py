"""X178 probe 12 (findings review 1): the (mechanism) and (reduced) score rows of a DR-TMLE fit are unit-invariant while their bar scales with the outcome (X178-F3)."""
import warnings; warnings.simplefilter("ignore")
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly import ATE, CausalStudy, PointTreatment
from cleverly.methods import DRTMLEMethod
from cleverly.validation import score_check
from cleverly.datasets import make_linear_ate
frame, _ = make_linear_ate(n=500, seed=3)
for c in (1e-3, 1.0, 1e3):
    f = frame.copy(); f["Y"] = f["Y"] * c
    st = CausalStudy(f, design=PointTreatment(outcome="Y", treatment="A", adjustment=("W1", "W2")))
    r = st.identify(ATE()).estimate(method=DRTMLEMethod(targeting=__import__("cleverly").Targeting(q_bounds=(float(f.Y.min())-abs(c), float(f.Y.max())+abs(c))), reduced_outcome_learner=LinearRegression(), reduced_mechanism_residual_learner=LinearRegression()), outcome_learner=LinearRegression(), treatment_learner=LogisticRegression(), random_state=0)
    for row in score_check(r).rows:
        if row.kind != "fluctuation": print(f"c={c:g} {row.name:22s} score={row.score:.3e} thr={row.threshold:.3e} init={row.score_initial:.3e}")
