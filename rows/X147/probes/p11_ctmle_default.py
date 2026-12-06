"""collaborative_tmle is listed for RiskRatio/OddsRatio/CounterfactualMean, but its default selection_estimand='ate' crashes."""
import warnings; warnings.filterwarnings("ignore")
from _common import law, run
from sklearn.linear_model import LogisticRegression
import cleverly as cv
from cleverly import CausalStudy, PointTreatment, CollaborativeTMLEMethod
df = law()
study = CausalStudy(df, design=PointTreatment(outcome="Y", treatment="A", adjustment=("W1","W2","W3","W4")))
L = dict(outcome_learner=LogisticRegression(), treatment_learner=LogisticRegression(), random_state=1)
for est, sel in [(cv.RiskRatio(), "rr"), (cv.OddsRatio(), "or"), (cv.CounterfactualMean(), "ey"), (cv.ATT(), "att")]:
    eff = study.identify(est)
    print(type(est).__name__, "listed:", any(m.name == "collaborative_tmle" and m.available for m in eff.available_methods()))
    run(f"{type(est).__name__} estimate('collaborative_tmle')", lambda: eff.estimate("collaborative_tmle", **L).to_frame()["psi"].tolist())
    run(f"{type(est).__name__} with selection_estimand={sel!r}", lambda: eff.estimate(CollaborativeTMLEMethod(selection_estimand=sel), **L).to_frame()["psi"].tolist())
