"""Time two A-cell axis fits that the plan's budget assumes at 0.3 s: learned rule (fold-evaluated
CV-TMLE, n=2000) and point-treatment survival (TimeToEvent, n=2000, 4 grid times, cross-fitted)."""
import time, statistics, warnings
warnings.filterwarnings("ignore")
from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures
from cleverly import (CausalStudy, PointTreatment, CrossFitting, LearnedRuleValue, ModelSpec,
                      TMLEMethod, TimeToEvent, RegimeContrast)
from cleverly.datasets import make_binary_outcome, make_point_survival
def timeit(label, fn, reps=3):
    ts = []
    for r in range(reps):
        t = time.process_time(); fn(r); ts.append(time.process_time() - t)
    print(f"{label}: median CPU {statistics.median(ts):.3f} s ({', '.join(f'{x:.2f}' for x in ts)})", flush=True)
frame, _ = make_binary_outcome(n=2000, seed=7)
study = CausalStudy(frame, design=PointTreatment(outcome="Y", treatment="A", adjustment=("W1", "W2", "W3")))
m = TMLEMethod(models=ModelSpec(outcome_learner=make_pipeline(PolynomialFeatures(2, interaction_only=True, include_bias=False),
        LogisticRegression(max_iter=1000)), treatment_learner=LogisticRegression(max_iter=1000)),
        cross_fitting=CrossFitting(n_folds=5, fold_evaluation=True))
timeit("learned rule CV-TMLE GLM n=2000", lambda r: study.estimate(LearnedRuleValue(), method=m, random_state=r))
frame, _ = make_point_survival(n=2000, seed=4, n_times=4)
design = TimeToEvent(time="time", event="event", treatment="A", baseline=("W1", "W2"), grid=(1, 2, 3, 4))
st = CausalStudy(frame, design=design)
timeit("TimeToEvent GLM cross-fit n=2000", lambda r: st.estimate(RegimeContrast({"arm1": 1, "arm0": 0}, reference="arm0", horizons=(2, 4)),
    outcome_learner=LinearRegression(), pseudo_learner=LinearRegression(), treatment_learner=LogisticRegression(max_iter=1000),
    cross_fit=True, random_state=r))
