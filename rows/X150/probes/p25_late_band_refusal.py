"""Count learner fits before the repeated-band refusal (handed over by X149).

The early guard (tmle.py ~3973) needs len(estimands) > 1; one estimand that expands into
several estimates (multi-arm ATE, strata) passes it and is refused at the band site
(tmle.py ~4540) after every repeat has fit.
"""
import warnings; warnings.filterwarnings('ignore')
from _law import *
from sklearn.linear_model import LogisticRegression
from cleverly import CausalStudy, PointTreatment, ATE, CounterfactualMean
from cleverly.estimators.tmle import TMLE

FITS = {"n": 0}
class CountLR(LogisticRegression):
    def fit(self, X, y, sample_weight=None):
        FITS["n"] += 1
        return super().fit(X, y, sample_weight=sample_weight)

def run(label, f):
    FITS["n"] = 0
    try:
        r = f(); print(label, "ok", "fits", FITS["n"])
    except Exception as e:
        print(label, type(e).__name__, "after fits", FITS["n"], "|", str(e)[:120])

d3 = draw(800, 1, arms=3)
d2 = draw(800, 2)
d2["S"] = (d2.w5 > 0).astype(int)
st3 = CausalStudy(d3, design=PointTreatment(outcome="Y", treatment="A", adjustment=COV))
st2s = CausalStudy(d2, design=PointTreatment(outcome="Y", treatment="A", adjustment=COV[:5]))
L = lambda: dict(outcome_learner=CountLR(max_iter=500), treatment_learner=CountLR(max_iter=500))
run("study 3-arm ATE repeats=2", lambda: st3.identify(ATE(reference=0)).estimate(**L(), repeats=2, random_state=1))
run("study 3-arm EY repeats=2", lambda: st3.identify(CounterfactualMean()).estimate(**L(), repeats=2, random_state=1))
X3 = d3[list(COV)].to_numpy(); A3 = d3.A.to_numpy(); Y3 = d3.Y.to_numpy()
run("engine 3-arm estimands=['ate'] repeats=2",
    lambda: TMLE(**L(), repeats=2, estimands=["ate"], random_state=1).fit(d3, outcome="Y", treatment="A", covariates=list(COV)))
st2s = CausalStudy(d2, design=PointTreatment(outcome="Y", treatment="A", adjustment=COV+("S",), strata=("S",)))
run("study strata ATE repeats=2", lambda: st2s.identify(ATE(reference=0)).estimate(**L(), repeats=2, random_state=1))
run("study 2-arm ATE repeats=2 (control)", lambda: CausalStudy(d2, design=PointTreatment(outcome="Y", treatment="A", adjustment=COV)).identify(ATE(reference=0)).estimate(**L(), repeats=2, random_state=1))
run("study 2-arm EY repeats=2", lambda: CausalStudy(d2, design=PointTreatment(outcome="Y", treatment="A", adjustment=COV)).identify(CounterfactualMean()).estimate(**L(), repeats=2, random_state=1))
