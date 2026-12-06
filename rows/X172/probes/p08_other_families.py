"""P08: default tests on continuous-time survival and structural fits; refusals on the families the
capability table marks unavailable; clustered subset rho by hand; sample_limit no-op; ladder refusals."""
import time, warnings, numpy as np, pandas as pd
warnings.simplefilter("ignore")
from scipy.special import expit
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly import (CausalStudy, RegimeContrast, TimeToEvent, InterventionalMediation, MediatedTreatment,
    ATE, PointTreatment, DRTMLEMethod, ModelSpec, CrossFitting)
from cleverly.validation import refute, planned_refits

def show(label, call):
    t0 = time.time()
    try:
        rep = call()
        print(f"[{label}] {time.time()-t0:.1f}s OK " + "; ".join(f"{t.name}:{t.rung}/{t.verdict}/{t.statistic if t.statistic is None else round(t.statistic,3)} n={len(t.values)}" for t in rep.tests))
        return rep
    except Exception as e:
        print(f"[{label}] {time.time()-t0:.1f}s {type(e).__name__}: {str(e)[:260]}")

# Continuous-time survival (UG survival-exact-times example, smaller).
rng = np.random.default_rng(0); n = 600
x = rng.normal(size=n); tr = rng.binomial(1, expit(x))
rate = np.exp(-1.5 + 0.5 * x - tr); et = rng.exponential(1 / rate); drop = rng.exponential(1 / 0.15, size=n)
exact = pd.DataFrame({"time": np.minimum(et, drop), "event": (et <= drop).astype(int), "treated": tr, "x": x})
cs = CausalStudy(exact, design=TimeToEvent(time="time", event="event", treatment="treated", baseline=("x",), grid="continuous")).estimate(
    RegimeContrast({"treated": 1, "control": 0}, reference="control", horizons=(2.0,)), random_state=0)
keys = list(cs.to_frame()["estimand"]); print("continuous survival keys:", keys)
k = [k for k in keys if k.startswith("ate_regimen")][0]
show("csurv default R=3", lambda: cs.diagnostics.refute(estimand=k, n_replicates=3))
show("csurv nco refused", lambda: cs.diagnostics.refute(estimand=k, tests=("negative_control_outcome",), negative_control_outcome=x))
show("csurv ladder refused", lambda: cs.diagnostics.refute(estimand=k, tests=("subset",), subset_fraction=(0.7, 0.4), n_replicates=3))
show("csurv bootstrap_stability", lambda: cs.diagnostics.refute(estimand=k, tests=("bootstrap_stability",), n_replicates=3))

# Structural nested mean model.
from cleverly.datasets import make_longitudinal
from cleverly.learners import GLM
from cleverly.longitudinal import StructuralNestedMean
frame, _ = make_longitudinal(n=600, seed=0, censoring=False)
snmm = StructuralNestedMean({"always": 1, "never": 0}, reference="never", blip_features={1: ["W1"], 2: ["W1", "A1"]},
    outcome_learner=GLM(family="binomial"), treatment_learner=GLM(family="binomial"), n_folds=2, random_state=0).fit(
    frame, outcome="Y", treatment=["A1", "A2"], baseline=["W1", "W2"], time_varying=[[], ["L2"]])
keys = list(snmm.to_frame()["estimand"]); print("snmm keys:", keys[:6])
show("snmm default R=3", lambda: snmm.diagnostics.refute(estimand=keys[0], n_replicates=3))

# Mediation: documented unavailable.
w1, w2 = rng.normal(size=1000), rng.normal(size=1000)
a = rng.binomial(1, expit(0.4 * w1)); z = rng.binomial(1, expit(-0.4 + a)); m = 0.5 * a + 0.6 * z + rng.normal(size=1000)
y = rng.binomial(1, expit(-0.8 + 0.5 * a + 0.5 * m))
med = CausalStudy(pd.DataFrame({"W1": w1, "W2": w2, "A": a, "Z": z, "M": m, "Y": y}), design=MediatedTreatment(outcome="Y", treatment="A", mediators=("M",), adjustment=("W1", "W2"), intermediate_confounder="Z")).estimate(
    InterventionalMediation(), outcome_learner=LogisticRegression(), treatment_learner=LogisticRegression(), intermediate_learner=LogisticRegression(), pseudo_learner=LinearRegression(), random_state=0)
show("mediation facade", lambda: med.diagnostics.refute(estimand="ide"))
show("mediation function", lambda: refute(med, estimand="ide"))
try:
    row = [r for r in med.assess().to_frame().itertuples() if "refut" in str(r).lower()]
    print("mediation assess refute row:", row[:1])
except Exception as e: print("assess:", type(e).__name__, str(e)[:150])

# Clustered subset: rho counts clusters.
rng = np.random.default_rng(4); n = 1200
W = rng.normal(size=(n, 2)); A = rng.binomial(1, expit(0.5 * W[:, 0])); cl = np.repeat(np.arange(120), 10)
Y = A + W[:, 0] + rng.normal(size=120)[cl] + rng.normal(size=n)
cdf = pd.DataFrame({"W1": W[:, 0], "W2": W[:, 1], "A": A, "Y": Y, "cl": cl})
cfit = CausalStudy(cdf, design=PointTreatment(outcome="Y", treatment="A", adjustment=("W1", "W2"), cluster="cl")).estimate(
    ATE(), outcome_learner=LinearRegression(), treatment_learner=LogisticRegression(), cross_fit=False, random_state=1)
rep = refute(cfit, tests=("subset",), random_state=2)
v = np.array(rep["subset"].values); se = cfit["ate"].plugin_std_error; N, M = 120, int(0.7 * 120)
print(f"clustered subset rho lib={rep['subset'].statistic:.10g} hand(clusters)={v.std(ddof=1)/(se*np.sqrt((N/M-1)*N/(N-1))):.10g}")

# sample_limit at or above N is a no-op bit for bit.
a1 = refute(cfit, random_state=2, n_replicates=4); a2 = refute(cfit, random_state=2, n_replicates=4, sample_limit=10_000)
print("sample_limit >= N no-op:", all(x.values == y.values for x, y in zip(a1.tests, a2.tests)), "applied:", getattr(a2.sample, "applied", None))
s = refute(cfit, random_state=2, n_replicates=4, sample_limit=60)
print("sampled clusters:", s.sample)

# Ladder on a DR-TMLE fit (TMLE only), replicate weights.
dr = CausalStudy(cdf.drop(columns="cl"), design=PointTreatment(outcome="Y", treatment="A", adjustment=("W1", "W2"))).estimate(
    ATE(), method=DRTMLEMethod(models=ModelSpec(outcome_learner=LinearRegression(), treatment_learner=LogisticRegression()), cross_fitting=CrossFitting(enabled=False)), random_state=1)
show("drtmle ladder", lambda: refute(dr, tests=("subset",), subset_fraction=(0.7, 0.3), n_replicates=3))
show("drtmle default R=3", lambda: refute(dr, n_replicates=3))
