import time, statistics, warnings
warnings.filterwarnings("ignore")
from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.ensemble import HistGradientBoostingRegressor, HistGradientBoostingClassifier
from cleverly import CausalStudy, LongitudinalTreatment, RegimeMean, ATE, PointTreatment
from cleverly.datasets import make_longitudinal, make_binary_outcome
frame, _ = make_longitudinal(n=1000, seed=3)
st = CausalStudy(frame, design=LongitudinalTreatment(outcome="Y", treatment=("A1", "A2"),
    baseline=("W1", "W2"), time_varying=((), ("L2",)), censoring=("C1", "C2")))
ts = []
for r in range(2):
    t = time.perf_counter()
    st.estimate(RegimeMean({"always": 1, "never": 0}), cross_fit=True, random_state=r,
        outcome_learner=HistGradientBoostingClassifier(max_depth=2, max_iter=100),
        pseudo_learner=HistGradientBoostingRegressor(max_depth=2, max_iter=100),
        treatment_learner=HistGradientBoostingClassifier(max_depth=2, max_iter=100))
    ts.append(time.perf_counter() - t)
print("LTMLE shallow HGB cross-fit n=1000 T=2:", [round(x, 2) for x in ts], flush=True)
frame, _ = make_binary_outcome(n=2000, seed=7)
eff = CausalStudy(frame, design=PointTreatment(outcome="Y", treatment="A", adjustment=("W1","W2","W3"))).identify(ATE(reference=0))
ts = []
for r in range(2):
    t = time.perf_counter()
    eff.estimate(method="drtmle", outcome_learner=HistGradientBoostingClassifier(max_depth=2, max_iter=100),
        treatment_learner=HistGradientBoostingClassifier(max_depth=2, max_iter=100), cross_fit=True, random_state=r)
    ts.append(time.perf_counter() - t)
print("DR-TMLE shallow HGB cross-fit n=2000 binary:", [round(x, 2) for x in ts], flush=True)
