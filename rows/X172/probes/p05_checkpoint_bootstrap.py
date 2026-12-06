"""P05: checkpoint resume equals uninterrupted (bit for bit), mismatch refusals, progress; bootstrap tests' witnesses."""
import numpy as np, tempfile, os, json
from _common import *
from cleverly.validation import refute, planned_refits, BootstrapMeasurementError, RelativeGaussianNoise, RefutationCheckpoint

df = frame(400, seed=4)
kw = dict(cross_fit=True, q_bounds=(df.Y.min() - 1, df.Y.max() + 1), random_state=5)
res = CausalStudy(df, design=design()).estimate(ATE(), outcome_learner=LinearRegression(), treatment_learner=LogisticRegression(), **kw)
bme = BootstrapMeasurementError(variables=("W1", "W2"))
call = dict(tests=("bootstrap_stability", "bootstrap_measurement_error"), n_replicates=40, bootstrap_measurement_error=bme, random_state=7)
full = refute(res, **call)
with tempfile.TemporaryDirectory() as d:
    seen = []
    class Stop(Exception): pass
    def prog(p):
        seen.append(p)
        if len(seen) == 55: raise Stop()
    try:
        refute(res, checkpoint=RefutationCheckpoint(d), progress=prog, **call)
    except Stop:
        print("stopped after", len(seen), "draws; files:", len(os.listdir(d)))
    print("planned with checkpoint:\n", planned_refits(res, checkpoint=RefutationCheckpoint(d), **call).to_frame()[["test", "refits", "stored"]])
    seen2 = []
    resumed = refute(res, checkpoint=RefutationCheckpoint(d), progress=seen2.append, **call)
    same = all(a.values == b.values and a.standard_errors == b.standard_errors and a.statistic == b.statistic and a.empirical_pvalue == b.empirical_pvalue for a, b in zip(full.tests, resumed.tests))
    print("resume == uninterrupted:", same, "| resumed progress calls:", len(seen2), "resumed flags:", sum(bool(p.resumed) for p in seen2))
    for label, change in {"other seed": dict(random_state=8), "other draws": dict(n_replicates=41), "other declaration": dict(bootstrap_measurement_error=BootstrapMeasurementError(variables=("W1",)))}.items():
        try:
            refute(res, checkpoint=RefutationCheckpoint(d), **{**call, **change}); print(label, "-> accepted")
        except Exception as e: print(label, "->", type(e).__name__, str(e)[:160])
    # other fit, same data
    res_b = CausalStudy(df, design=design()).estimate(ATE(), outcome_learner=LinearRegression(fit_intercept=False), treatment_learner=LogisticRegression(), **kw)
    try:
        refute(res_b, checkpoint=RefutationCheckpoint(d), **call); print("other learner params -> accepted")
    except Exception as e: print("other learner params ->", type(e).__name__, str(e)[:160])
# Zero-noise measurement error versus stability on the same seed.
z = BootstrapMeasurementError(variables=("W1",), numeric_noise=RelativeGaussianNoise(0.0), categorical_change_probability=0.0)
a = refute(res, tests=("bootstrap_measurement_error",), bootstrap_measurement_error=z, n_replicates=40, random_state=7)
b = refute(res, tests=("bootstrap_stability",), n_replicates=40, random_state=7)
va, vb = np.array(a.tests[0].values), np.array(b.tests[0].values)
print("zero-noise ME vs stability: max diff", np.max(np.abs(va - vb)), "means", va.mean(), vb.mean())
print(full.summary())
