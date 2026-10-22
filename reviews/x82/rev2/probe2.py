import os, time, statistics, warnings
warnings.filterwarnings("ignore")
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly import ATE, CausalStudy, PointTreatment, LongitudinalTreatment, RegimeMean
from cleverly.datasets import make_linear_ate, make_longitudinal, make_binary_outcome
def timeit(label, fn, reps=3):
    ts = []
    for r in range(reps):
        t = time.perf_counter()
        try: fn(r)
        except Exception as e: print(label, "ERROR", type(e).__name__, str(e)[:200]); return
        ts.append(time.perf_counter() - t)
    print(f"{label}: median {statistics.median(ts):.3f} s", flush=True)
frame, _ = make_binary_outcome(n=2000, seed=7)
print(list(frame.columns))
adj = tuple(c for c in frame.columns if c.startswith("W"))
eff = CausalStudy(frame, design=PointTreatment(outcome="Y", treatment="A", adjustment=adj)).identify(ATE(reference=0))
print(eff.available_methods() if hasattr(eff,"available_methods") else "")
for m in ("tmle", "ctmle", "drtmle"):
    for cf in (False, True):
        timeit(f"{m} binary GLM cf={cf} n=2000", lambda r: eff.estimate(method=m, outcome_learner=LogisticRegression(max_iter=1000),
               treatment_learner=LogisticRegression(max_iter=1000), cross_fit=cf, random_state=r))
frame, _ = make_longitudinal(n=1000, seed=3)
st = CausalStudy(frame, design=LongitudinalTreatment(outcome="Y", treatment=("A1", "A2"),
    baseline=("W1", "W2"), time_varying=((), ("L2",)), censoring=("C1", "C2")))
for m in ("ltmle", "sdr", "sequential_gcomputation", "sequential_ipw"):
    timeit(f"{m} GLM n=1000", lambda r: st.estimate(RegimeMean({"always": 1, "never": 0}), method=m,
        outcome_learner=LogisticRegression(max_iter=1000), pseudo_learner=LinearRegression(),
        treatment_learner=LogisticRegression(max_iter=1000)))
timeit("ltmle GLM cross_fit n=1000", lambda r: st.estimate(RegimeMean({"always": 1, "never": 0}), cross_fit=True,
        outcome_learner=LogisticRegression(max_iter=1000), pseudo_learner=LinearRegression(),
        treatment_learner=LogisticRegression(max_iter=1000), random_state=r))
