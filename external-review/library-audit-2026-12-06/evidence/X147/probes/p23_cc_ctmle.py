"""ConditionalContrast: collaborative_tmle is listed with no 'only' note but refuses at its default strategy."""
import warnings; warnings.filterwarnings("ignore")
import cleverly as cv
from cleverly import CausalStudy, PointTreatment, CollaborativeTMLEMethod
from cleverly.bases import Modifiers, Linear
from sklearn.linear_model import LogisticRegression
from _common import law, run
e = CausalStudy(law(), design=PointTreatment(outcome="Y", treatment="A", adjustment=("W1", "W2"))).identify(cv.ConditionalContrast(Modifiers(["W1"], domains={"W1": (-4, 4)}), model=Linear(["W1"])))
print([(m.name, m.available, m.only) for m in e.available_methods() if m.name == "collaborative_tmle"])
L = dict(outcome_learner=LogisticRegression(), treatment_learner=LogisticRegression(), random_state=0)
run("default", lambda: e.estimate("collaborative_tmle", **L))
run("strategy='oat', oat_design='per_arm'", lambda: e.estimate(CollaborativeTMLEMethod(strategy="oat", oat_design="per_arm"), **L).to_frame()[["estimand", "psi"]].values.tolist())
