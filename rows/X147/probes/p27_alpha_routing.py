"""Where does an `alpha=` override go on riesz_tmle, whose RieszTargeting also has an `alpha` field (a probability bound, 0.9995)?"""
import warnings; warnings.filterwarnings("ignore")
from sklearn.linear_model import LogisticRegression
from cleverly import CausalStudy, PointTreatment, ATE, RieszTMLEMethod, Inference, RieszTargeting
from _common import law
e = CausalStudy(law(), design=PointTreatment(outcome="Y", treatment="A", adjustment=("W1", "W2"))).identify(ATE())
L = dict(outcome_learner=LogisticRegression(), random_state=3)
def show(label, r):
    f = r.to_frame(); print(f"{label:45s}", f[["psi", "ci_lower", "ci_upper"]].values.round(5).tolist())
show("default", e.estimate("riesz_tmle", **L))
show("alpha=0.1 override", e.estimate("riesz_tmle", alpha=0.1, **L))
show("Inference(alpha=0.1)", e.estimate(RieszTMLEMethod(inference=Inference(alpha=0.1)), **L))
show("RieszTargeting(alpha=0.9)", e.estimate(RieszTMLEMethod(targeting=RieszTargeting(alpha=0.9)), **L))
