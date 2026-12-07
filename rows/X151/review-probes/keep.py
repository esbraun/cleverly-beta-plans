import warnings, traceback; warnings.simplefilter("ignore")
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression as LR
from cleverly import ATE, CausalStudy, PointTreatment, ReplicateDesign, CaseControl
from cleverly.datasets import make_binary_outcome
f, _ = make_binary_outcome(n=1600, seed=3); rng = np.random.default_rng(3)
f["pi"] = np.where(f.Y == 1, 0.8, 0.3); f["C"] = (rng.random(1600) < f.pi).astype(float); f.loc[f.C == 0, ["W3"]] = np.nan
tp = CausalStudy(f, design=PointTreatment(outcome="Y", treatment="A", adjustment=("W1","W2","W3"), phase_two="C", phase_one=("W1","W2","Y","A"), sampling_probability="pi"))
h, _ = make_binary_outcome(n=1600, seed=5)
cc = CausalStudy(h, design=PointTreatment(outcome="Y", treatment="A", adjustment=("W1","W2","W3"), case_control=CaseControl(prevalence=0.3)))
g, _ = make_binary_outcome(n=1600, seed=4); g["w"] = rng.uniform(0.5, 2, 1600); psu = np.arange(1600) % 32; g["psu"] = psu
cols = {f"r{k}": g["w"].to_numpy()*np.where(psu==k, 0.0, 32/31) for k in range(32)}; g = pd.concat([g, pd.DataFrame(cols)], axis=1)
rp = CausalStudy(g, design=PointTreatment(outcome="Y", treatment="A", adjustment=("W1","W2","W3"), weights="w", cluster="psu", replicates=ReplicateDesign(columns=tuple(cols), type="JK1")))
for name, st, kw in (("two-phase in sample", tp, dict(cross_fit=False)), ("two-phase cf", tp, {}), ("case-control cf", cc, {}), ("JK1 refit", rp, dict(cross_fit=False, replicate_variance="refit"))):
    for keep in (False, True):
        try:
            r = st.estimate(ATE(), outcome_learner=LR(max_iter=1000), treatment_learner=LR(max_iter=1000), random_state=0, keep_learners=keep, **kw)
            e = r["ate"]
            try: se = e.std_error
            except Exception as ex: se = "SE: " + str(ex)
            print(name, "keep", keep, e.psi, se, flush=True)
        except Exception as ex:
            print(name, "keep", keep, type(ex).__name__, str(ex), flush=True)
r = rp.estimate(ATE(), outcome_learner=LR(max_iter=1000), treatment_learner=LR(max_iter=1000), random_state=0, keep_learners=True, cross_fit=False, replicate_variance="refit")
e = r["ate"]
for k in ("replicates", "replicate"):
    pass
print([a for a in dir(e) if "fail" in a or "replic" in a])
rec = getattr(e, "replicate", None) or getattr(e, "replicates", None)
print(type(rec), str(getattr(rec, "failures", rec))[:600])
