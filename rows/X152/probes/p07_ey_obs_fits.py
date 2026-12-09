"""Complete-outcome NaturalCourseMean: the estimate is mean(Y) and "estimates no nuisance",
yet the fit trains the outcome and treatment learners. Count fits and time them."""
import warnings, time, numpy as np
from sklearn.ensemble import HistGradientBoostingClassifier
from cleverly import CausalStudy, PointTreatment, NaturalCourseMean
from _law import *
warnings.simplefilter("ignore")
class Count(HistGradientBoostingClassifier):
    n = 0
    def fit(self, X, y, sample_weight=None):
        type(self).n += 1; return super().fit(X, y, sample_weight=sample_weight)
df = draw(20000, 1)
st = CausalStudy(df, design=PointTreatment(outcome="Y", treatment="A", adjustment=COV))
eff = st.identify(NaturalCourseMean())
print(eff.planned_fits(outcome_learner=Count(), treatment_learner=Count()))
for cf in (True, False):
    Count.n = 0; t = time.time()
    r = eff.estimate(outcome_learner=Count(), treatment_learner=Count(), cross_fit=cf, random_state=1)
    print(f"cross_fit={cf}: learner fits={Count.n} wall={time.time()-t:.1f}s keys={list(r.keys())} psi={r.to_frame().psi.iloc[0]:.6f} mean(Y)={df.Y.mean():.6f}")
