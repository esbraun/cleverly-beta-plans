"""X165 p08: coverage gaps from findings review 1 (T6 degenerate rules and fold record, keep_learners,
max_memory_bytes, one-node SNMM vs point TMLE, zero / extreme weights, 1,000-level categorical,
SNMM F1 pattern at a three-level node, p > n for BP)."""
import warnings, time
import numpy as np, pandas as pd
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly.datasets import make_longitudinal
from cleverly.learners import GLM
from cleverly.longitudinal import LTMLE, LearnedRegimen, StructuralNestedMean, BlipProjection
warnings.simplefilter("ignore")
def show(tag, fn):
    t = time.time()
    try: print(f"{tag:60s} {fn()} ({time.time()-t:.1f}s)")
    except Exception as e: print(f"{tag:60s} {type(e).__name__}: {str(e)[:220]}")
frame, _ = make_longitudinal(n=2000, seed=0)
kw = dict(outcome="Y", treatment=["A1", "A2"], baseline=["W1", "W2"], time_varying=[[], ["L2"]], censoring=["C1", "C2"])
LT = lambda **o: LTMLE(**{**dict(regimens=LearnedRegimen(), outcome_learner=LogisticRegression(max_iter=1000), pseudo_learner=LinearRegression(),
    treatment_learner=LogisticRegression(max_iter=1000), censoring_learner=LogisticRegression(max_iter=1000), n_folds=5, random_state=0), **o})
# T6 fold record: each row's rule comes from the fold that did not train on it
r = LT().fit(frame, **kw); rec = r.learned_regimen
print("fold_rules", np.shape(rec.fold_rules), "fold weights", rec.fold_weights)
# T6 degenerate: treatment strongly helps everywhere -> rules always fire; value should match always-treat static fit
f2 = frame.copy()
always = LTMLE({"always": 1, "never": 0}, outcome_learner=LogisticRegression(max_iter=1000), pseudo_learner=LinearRegression(),
    treatment_learner=LogisticRegression(max_iter=1000), censoring_learner=LogisticRegression(max_iter=1000), n_folds=5, random_state=0).fit(frame, **kw)
lv = r["ey_regimen[learned regimen]"]; av = always["ey_regimen[always]"]
print(f"T6 learned (fires ~99%) {lv.psi:.4f} [{lv.ci[0]:.3f},{lv.ci[1]:.3f}] vs always-treat {av.psi:.4f} [{av.ci[0]:.3f},{av.ci[1]:.3f}]")
# never-fire: flip the outcome so treatment always hurts
fn = frame.assign(Y=1 - frame["Y"])
rn = LT().fit(fn, **kw); nv = LTMLE({"always": 1, "never": 0}, outcome_learner=LogisticRegression(max_iter=1000), pseudo_learner=LinearRegression(),
    treatment_learner=LogisticRegression(max_iter=1000), censoring_learner=LogisticRegression(max_iter=1000), n_folds=5, random_state=0).fit(fn, **kw)
print(f"T6 never-fire: learned {rn['ey_regimen[learned regimen]'].psi:.4f} vs never {nv['ey_regimen[never]'].psi:.4f}; describe: {rn.learned_regimen.describe()[-200:]}")
# SNMM keep_learners and the three-level F1 pattern
sf, _ = make_longitudinal(n=1500, seed=1, censoring=False)
skw = dict(outcome="Y", treatment=["A1", "A2"], baseline=["W1", "W2"], time_varying=[[], ["L2"]])
S = lambda **o: StructuralNestedMean({"a": 1, "n": 0}, reference="n", blip_features={1: ["W1"], 2: ["W1", "A1"]}, outcome_learner=GLM(family="binomial"), treatment_learner=GLM(family="binomial"), n_folds=2, random_state=0, **o)
b = S().fit(sf, **skw).to_frame()["psi"].to_numpy()
show("SNMM keep_learners=True changes no number", lambda: np.abs(S(keep_learners=True).fit(sf, **skw).to_frame()["psi"].to_numpy() - b).max())
show("SNMM max_memory_bytes accepted?", lambda: S(max_memory_bytes=10**7).fit(sf, **skw))
show("BP max_memory_bytes accepted?", lambda: BlipProjection(max_memory_bytes=10**7).fit(sf, **skw))
show("SNMM zero weights on 10% rows", lambda: S().fit(sf.assign(w=np.where(np.arange(len(sf)) % 10 == 0, 0.0, 1.0)), weights="w", **skw).to_frame()[["psi", "support"]].head(2).to_dict("records"))
show("SNMM extreme weights (1e6 on one row)", lambda: S().fit(sf.assign(w=np.where(np.arange(len(sf)) == 0, 1e6, 1.0)), weights="w", **skw).to_frame()[["psi", "std_err"]].head(2).to_dict("records"))
rng = np.random.default_rng(0)
big = sf.assign(cat=pd.Categorical(rng.integers(0, 1000, len(sf)).astype(str)))
show("SNMM 1,000-level categorical adjustment column", lambda: S().fit(big, outcome="Y", treatment=["A1","A2"], baseline=["W1","W2","cat"], time_varying=[[], ["L2"]]).to_frame()["psi"].head(2).tolist())
# one-node SNMM intercept vs point TMLE ATE (T8 one-node agreement)
import cleverly
one = sf.assign(Y=sf["Y"])
s1 = StructuralNestedMean({"a": 1, "n": 0}, reference="n", outcome_learner=GLM(family="binomial"), treatment_learner=GLM(family="binomial"), n_folds=5, random_state=0) \
    .fit(one, outcome="Y", treatment=["A1"], baseline=["W1", "W2"])
pt = cleverly.CausalStudy(one, design=cleverly.PointTreatment(treatment="A1", outcome="Y", adjustment=("W1", "W2"))).estimate(cleverly.ATE(), outcome_learner=GLM(family="binomial"), treatment_learner=GLM(family="binomial"), random_state=0) if hasattr(cleverly, "PointTreatment") else None
e = s1["blip[A1:1.0:intercept]"]
print(f"one-node SNMM blip {e.psi:.4f} (SE {e.std_error:.4f})", "point ATE:", None if pt is None else f"{pt["ate"].psi:.4f} (SE {pt["ate"].std_error:.4f})")
# three-level node 2 deterministic given A1 == 1
s3 = sf.copy(); s3["A2"] = np.where(s3.A1 == 1, 2, rng.integers(0, 3, len(s3)))
from sklearn.ensemble import HistGradientBoostingClassifier, HistGradientBoostingRegressor
show("SNMM 3-level node, A2=2 when A1=1, HGB", lambda: StructuralNestedMean({"a": [1, 2], "n": [0, 0]}, reference="n", blip_features={2: ["A1"]},
    outcome_learner=HistGradientBoostingRegressor(max_iter=100), treatment_learner=HistGradientBoostingClassifier(max_iter=100), n_folds=5, random_state=0)
    .fit(s3.assign(Y=s3.Y.astype(float)), family="gaussian", **skw).to_frame()[["estimand", "psi", "std_err", "support"]].to_string())
# BP p > n
wide = pd.concat([sf.head(40).reset_index(drop=True), pd.DataFrame(rng.normal(size=(40, 60)), columns=[f"z{j}" for j in range(60)])], axis=1)
show("BP p > n", lambda: BlipProjection(outcome_learner=GLM(family="binomial"), treatment_learner=GLM(family="binomial"), n_folds=2, random_state=0).fit(wide, outcome="Y", treatment=["A1","A2"], baseline=["W1","W2"] + [f"z{j}" for j in range(60)], time_varying=[[], ["L2"]]))
