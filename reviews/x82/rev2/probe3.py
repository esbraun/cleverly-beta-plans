import time, statistics, warnings
warnings.filterwarnings("ignore")
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly import ATE, CausalStudy, PointTreatment, LongitudinalTreatment, RegimeMean
from cleverly.datasets import make_linear_ate, make_longitudinal
def timeit(label, fn, reps=3):
    ts = []
    for r in range(reps):
        t = time.perf_counter()
        try: fn(r)
        except Exception as e: print(label, "ERROR", type(e).__name__, str(e)[:300]); return
        ts.append(time.perf_counter() - t)
    print(f"{label}: median {statistics.median(ts):.3f} s", flush=True)
frame, _ = make_linear_ate(n=2000, seed=7)
eff = CausalStudy(frame, design=PointTreatment(outcome="Y", treatment="A", adjustment=("W1","W2","W3","W4"))).identify(ATE(reference=0))
lo, hi = float(frame["Y"].min()) - 1, float(frame["Y"].max()) + 1
for m in ("collaborative_tmle", "drtmle"):
    for cf in (False, True):
        kw = dict(q_bounds=(lo, hi)) if cf else {}
        timeit(f"{m} GLM cf={cf} n=2000", lambda r: eff.estimate(method=m, outcome_learner=LinearRegression(),
               treatment_learner=LogisticRegression(max_iter=1000), cross_fit=cf, random_state=r, **kw))
frame, _ = make_longitudinal(n=1000, seed=3)
st = CausalStudy(frame, design=LongitudinalTreatment(outcome="Y", treatment=("A1", "A2"),
    baseline=("W1", "W2"), time_varying=((), ("L2",)), censoring=("C1", "C2")))
for m in ("gcomp", "ipw", "ipsi"):
    timeit(f"{m} GLM n=1000", lambda r: st.estimate(RegimeMean({"always": 1, "never": 0}), method=m,
        outcome_learner=LogisticRegression(max_iter=1000), pseudo_learner=LinearRegression(),
        treatment_learner=LogisticRegression(max_iter=1000)))
