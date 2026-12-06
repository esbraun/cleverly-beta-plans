"""X163 probe 13: known mechanisms (doc example; declared mechanism never replaced by a learner),
cluster jackknife, Markov order at 4 nodes, global state left alone."""
import warnings
import numpy as np, pandas as pd
from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from cleverly import CausalStudy, LongitudinalTreatment, RegimeContrast
from cleverly.datasets import make_longitudinal
from cleverly.longitudinal import LTMLE
warnings.simplefilter("ignore")
smart_rng = np.random.default_rng(2)
severe = smart_rng.binomial(1, 0.5, 2_000); first = smart_rng.binomial(1, 0.5, 2_000)
stay_chance = np.where(severe == 1, 0.8, 0.9); stayed = smart_rng.binomial(1, stay_chance)
responded = smart_rng.binomial(1, 0.3 + 0.3 * first - 0.1 * severe)
second_chance = np.where(responded == 1, 0.6, 0.3); second = smart_rng.binomial(1, second_chance)
chance = 0.2 + 0.2 * first + 0.15 * second + 0.2 * responded - 0.1 * severe
trial = pd.DataFrame({"severe": severe, "first": first, "stayed": stayed, "responded": responded, "second": second, "stayed_2": 1,
    "recovered": smart_rng.binomial(1, chance), "first_0": 0.5, "first_1": 0.5, "second_0": 1 - second_chance, "second_1": second_chance,
    "stay_chance": stay_chance, "stay_2": 1.0}).astype(float)
trial.loc[stayed == 0, ["responded", "second", "stayed_2", "recovered"]] = np.nan
smart = LongitudinalTreatment(outcome="recovered", treatment=("first", "second"), baseline=("severe",), time_varying=((), ("responded",)),
    censoring=("stayed", "stayed_2"), treatment_probabilities={"first": {0: "first_0", 1: "first_1"}, "second": {0: "second_0", 1: "second_1"}},
    censoring_probabilities={"stayed": "stay_chance", "stayed_2": "stay_2"})
st = CausalStudy(trial, design=smart)
K = "ate_regimen[always vs never]"
out = []
for extra in ({}, {"treatment_learner": DecisionTreeClassifier(max_depth=2), "censoring_learner": DecisionTreeClassifier(max_depth=3)}):
    try:
        f = st.estimate(RegimeContrast({"always": 1, "never": 0}, reference="never"), outcome_learner=LogisticRegression(max_iter=1000),
                        pseudo_learner=LinearRegression(), cross_fit=False, random_state=0, **extra)
        e = f[K]; out.append(e.psi); print("known mech", list(extra), e.psi, e.ci, e.support.label)
        print("  summary model lines:", [l.strip() for l in f.summary().splitlines() if "model" in l.lower()][:4])
    except Exception as ex:
        print("known mech", list(extra), "!!", type(ex).__name__, str(ex)[:250])
# jackknife
frame, truth = make_longitudinal(n=2000, seed=2, cluster_size=40)
kw = dict(outcome_learner=LogisticRegression(max_iter=1000), pseudo_learner=LinearRegression(), treatment_learner=LogisticRegression(max_iter=1000), censoring_learner=LogisticRegression(max_iter=1000))
spec = dict(outcome="Y", treatment=["A1", "A2"], baseline=["W1", "W2"], time_varying=[[], ["L2"]], censoring=["C1", "C2"])
for cv in ("influence_curve", "jackknife"):
    try:
        r = LTMLE({"always": 1, "never": 0}, reference="never", n_folds=3, random_state=0, cluster_variance=cv, **kw).fit(frame, **spec, id="id")
        print("cluster_variance", cv, r[K].psi, r[K].std_error, r[K].support.label)
    except Exception as ex:
        print("cluster_variance", cv, "!!", type(ex).__name__, str(ex)[:200])
# Markov at 4 nodes (synthetic, Markov(1) law)
rng = np.random.default_rng(1); n = 4000; T = 4
d = {"W": rng.normal(size=n)}; prevL = d["W"].copy(); prevA = np.zeros(n)
tv = []
for t in range(1, T + 1):
    L = 0.5 * prevL + 0.5 * prevA + rng.normal(size=n)
    if t > 1: d[f"L{t}"] = L; tv.append([f"L{t}"])
    else: tv.append([])
    A = (rng.random(n) < 1 / (1 + np.exp(-0.5 * L))).astype(float); d[f"A{t}"] = A; prevL, prevA = L, A
d["Y"] = (rng.random(n) < 1 / (1 + np.exp(-(0.5 * prevL + 0.5 * prevA - 0.2)))).astype(float)
df = pd.DataFrame(d)
for mo in (None, 1, 2):
    try:
        des = LongitudinalTreatment(outcome="Y", treatment=tuple(f"A{t}" for t in range(1, T + 1)), baseline=("W",), time_varying=tuple(tuple(x) for x in tv), **({"markov_order": mo} if mo is not None else {}))
        r = CausalStudy(df, design=des).estimate(RegimeContrast({"always": 1, "never": 0}, reference="never"), n_folds=3, random_state=0,
              outcome_learner=LinearRegression(), pseudo_learner=LinearRegression(), treatment_learner=LogisticRegression(max_iter=1000))
        print("markov_order", mo, round(r[K].psi, 4), round(r[K].std_error, 4), r[K].support.label)
    except Exception as ex:
        print("markov_order", mo, "!!", type(ex).__name__, str(ex)[:200])
# global state
import matplotlib as mpl
s0 = np.random.get_state()[1][:3].copy(); f0 = list(warnings.filters); rc0 = dict(mpl.rcParams)
LTMLE({"always": 1, "never": 0}, reference="never", n_folds=3, **kw).fit(frame, **spec)
print("numpy global RNG untouched", np.array_equal(np.random.get_state()[1][:3], s0), "| warning filters untouched", f0 == list(warnings.filters),
      "| rcParams untouched", rc0 == dict(mpl.rcParams))
