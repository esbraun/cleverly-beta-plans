"""X82 rev 2 timing probe: one fit per configuration, median of 3, single thread."""
import os, time, statistics, warnings
os.environ.setdefault("OMP_NUM_THREADS", "1")
warnings.filterwarnings("ignore")
import cleverly
from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.ensemble import HistGradientBoostingRegressor, HistGradientBoostingClassifier
from cleverly import ATE, CausalStudy, PointTreatment, LongitudinalTreatment, RegimeMean
from cleverly.datasets import make_linear_ate, make_longitudinal, make_longitudinal_survival

print("cleverly", cleverly.__file__)

def timeit(label, fn, reps=3):
    ts = []
    for r in range(reps):
        t = time.perf_counter(); fn(r); ts.append(time.perf_counter() - t)
    print(f"{label}: median {statistics.median(ts):.3f} s (runs {', '.join(f'{x:.2f}' for x in ts)})", flush=True)

for n in (500, 2000):
    frame, _ = make_linear_ate(n=n, seed=7)
    eff = CausalStudy(frame, design=PointTreatment(outcome="Y", treatment="A",
                      adjustment=("W1", "W2", "W3", "W4"))).identify(ATE(reference=0))
    timeit(f"TMLE GLM in-sample n={n}", lambda r: eff.estimate(outcome_learner=LinearRegression(),
           treatment_learner=LogisticRegression(max_iter=1000), cross_fit=False, random_state=r))
    lo, hi = float(frame["Y"].min()) - 1, float(frame["Y"].max()) + 1
    timeit(f"TMLE GLM cross-fit n={n}", lambda r: eff.estimate(outcome_learner=LinearRegression(),
           treatment_learner=LogisticRegression(max_iter=1000), cross_fit=True, q_bounds=(lo, hi), random_state=r))
    timeit(f"TMLE HGB(shallow) cross-fit n={n}", lambda r: eff.estimate(
           outcome_learner=HistGradientBoostingRegressor(max_depth=2, max_iter=100),
           treatment_learner=HistGradientBoostingClassifier(max_depth=2, max_iter=100),
           cross_fit=True, q_bounds=(lo, hi), random_state=r))

for n in (1000,):
    frame, _ = make_longitudinal(n=n, seed=3)
    st = CausalStudy(frame, design=LongitudinalTreatment(outcome="Y", treatment=("A1", "A2"),
        baseline=("W1", "W2"), time_varying=((), ("L2",)), censoring=("C1", "C2")))
    timeit(f"LTMLE GLM in-sample end-of-study n={n}", lambda r: st.estimate(
        RegimeMean({"always": 1, "never": 0}), outcome_learner=LinearRegression(),
        pseudo_learner=LinearRegression(), treatment_learner=LogisticRegression(max_iter=1000)))
    frame, _ = make_longitudinal_survival(n=n, seed=3)
    st2 = CausalStudy(frame, design=LongitudinalTreatment(outcome=("Y1", "Y2"), treatment=("A1", "A2"),
        baseline=("W1", "W2"), time_varying=((), ("L2",)), censoring=("C1", "C2")))
    timeit(f"LTMLE GLM survival n={n}", lambda r: st2.estimate(
        RegimeMean({"always": 1, "never": 0}, horizons=(1, 2)), outcome_learner=LinearRegression(),
        pseudo_learner=LinearRegression(), treatment_learner=LogisticRegression(max_iter=1000)))
