import time, warnings, os, resource, sys
warnings.filterwarnings("ignore")
from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.ensemble import HistGradientBoostingRegressor, HistGradientBoostingClassifier
from cleverly import CausalStudy, LongitudinalTreatment, RegimeMean
from cleverly.datasets import make_longitudinal
frame, _ = make_longitudinal(n=1000, seed=3)
st = CausalStudy(frame, design=LongitudinalTreatment(outcome="Y", treatment=("A1", "A2"),
    baseline=("W1", "W2"), time_varying=((), ("L2",)), censoring=("C1", "C2")))
for r in range(2):
    t = time.perf_counter(); c0 = time.process_time()
    st.estimate(RegimeMean({"always": 1, "never": 0}), cross_fit=True, random_state=r,
        outcome_learner=HistGradientBoostingClassifier(max_depth=2, max_iter=100),
        pseudo_learner=HistGradientBoostingRegressor(max_depth=2, max_iter=100),
        treatment_learner=HistGradientBoostingClassifier(max_depth=2, max_iter=100))
    print(f"OMP={os.environ.get('OMP_NUM_THREADS')} wall {time.perf_counter()-t:.2f} cpu {time.process_time()-c0:.2f}", flush=True)
