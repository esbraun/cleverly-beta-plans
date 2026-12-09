"""X165 p03: StructuralNestedMean refusal table (TR structural-dynamic-effects#refusals) and C3 edges."""
import warnings, time
import numpy as np, pandas as pd
import cleverly
from cleverly.datasets import make_longitudinal
from cleverly.learners import GLM
from cleverly.longitudinal import StructuralNestedMean, DynamicRegimen, Repeated

warnings.simplefilter("ignore")
cframe, _ = make_longitudinal(n=400, seed=0, censoring=True)
frame, _ = make_longitudinal(n=400, seed=0, censoring=False)
kw = dict(outcome="Y", treatment=["A1", "A2"], baseline=["W1", "W2"], time_varying=[[], ["L2"]])
L = dict(outcome_learner=GLM(family="binomial"), treatment_learner=GLM(family="binomial"), n_folds=2, random_state=0)
def show(tag, make_fit):
    t = time.time()
    try:
        r = make_fit()
        print(f"{tag:55s} -> FIT ({time.time()-t:.1f}s)", getattr(r, "inference_status", ""))
        return r
    except Exception as e:
        reason = getattr(getattr(e, "refusal", None), "code", None) or getattr(e, "reason", None) or getattr(e, "code", None)
        print(f"{tag:55s} -> {type(e).__name__} [{reason}] ({time.time()-t:.1f}s): {str(e)[:220]}")
F = {1: ["W1"], 2: ["W1", "A1"]}
SN = lambda reg={"always": 1, "never": 0}, ref="never", **o: StructuralNestedMean(reg, reference=ref, blip_features=o.pop("bf", F), **{**L, **o})
rule = DynamicRegimen("rule", (1, lambda h: (h["L2"] > 0).astype(int)), rule_kind="known")
show("rule regimen", lambda: SN({"rule": rule, "never": 0}).fit(frame, **kw))
show("censoring column", lambda: SN().fit(cframe, censoring=["C1", "C2"], **kw))
fu = cframe.copy(); fu["L2"] = fu["L2"].fillna(0)
show("censored outcome NaN Y (no censoring col)", lambda: SN().fit(fu.assign(Y=fu["Y"].where(fu["C2"] == 1)), **kw))
show("msm=", lambda: SN(msm="x").fit(frame, **kw))
show("markov_order=", lambda: SN(markov_order=1).fit(frame, **kw))
show("horizons=", lambda: SN(horizons=[1]).fit(frame, **kw))
show("pseudo_learner=", lambda: SN(pseudo_learner=GLM()).fit(frame, **kw))
show("censoring_learner=", lambda: SN(censoring_learner=GLM()).fit(frame, **kw))
show("unknown kwarg foo=", lambda: SN(foo=1).fit(frame, **kw))
show("treatment_probabilities= at fit", lambda: SN().fit(frame, treatment_probabilities={"A1": 0.5}, **kw))
show("feature reads later covariate (node1 L2)", lambda: SN(bf={1: ["L2"], 2: ["W1"]}).fit(frame, **kw))
show("feature reads later treatment (node1 A2)", lambda: SN(bf={1: ["A2"], 2: ["W1"]}).fit(frame, **kw))
show("feature unknown column", lambda: SN(bf={1: ["ZZ"], 2: ["W1"]}).fit(frame, **kw))
show("feature reads covariate L2 at node2 + regimen", lambda: SN(bf={1: ["W1"], 2: ["L2"]}).fit(frame, **kw))
show("feature reads covariate L2 at node2, no regimen", lambda: StructuralNestedMean(blip_features={1: ["W1"], 2: ["L2"]}, **L).fit(frame, **kw))
show("node key out of range (3)", lambda: SN(bf={1: ["W1"], 3: ["W1"]}).fit(frame, **kw))
show("node key by column name", lambda: SN(bf={"A1": ["W1"], "A2": ["W1"]}).fit(frame, **kw))
show("product feature tuple", lambda: SN(bf={1: [("W1", "W2")], 2: ["W1"]}).fit(frame, **kw))
show("held baseline treatment", lambda: SN().fit(frame, outcome="Y", treatment="A1", baseline=["W1", "W2"], time_varying=[[], ["L2"]]))
show("repeated outcome", lambda: SN().fit(frame.assign(Y1=frame["Y"]), outcome=Repeated(["Y1", "Y"]), treatment=["A1","A2"], baseline=["W1","W2"], time_varying=[[], ["L2"]]))
show("n_folds=1 GLM", lambda: SN(n_folds=1).fit(frame, **kw))
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
r = show("n_folds=1 forest", lambda: SN(n_folds=1, outcome_learner=RandomForestClassifier(50, random_state=0), treatment_learner=RandomForestClassifier(50, random_state=0)).fit(frame, **kw))
if r is not None:
    try: print("   ci:", r["ate_regimen[always vs never]"].ci)
    except Exception as e: print("   ci raises", type(e).__name__, str(e)[:150])
    show("   check_model on withheld status", lambda: r.check_model())
show("check_model cross-fitted", lambda: SN().fit(frame, **kw).check_model())
# dose node with range excluding 0
fd = frame.copy(); fd["A1"] = 1 + np.random.default_rng(0).uniform(0, 1, len(fd)); fd["A2"] = np.random.default_rng(1).uniform(-1, 1, len(fd))
show("dose node excluding 0", lambda: SN({"hi": [1.5, 0.0], "lo": [1.2, 0.0]}, "lo", outcome_learner=GLM(family="gaussian"), regression_learner=GLM(family="gaussian")).fit(fd.assign(Y=fd["Y"].astype(float)), continuous_treatment=["A1","A2"], family="gaussian", **kw))
fd2 = frame.copy(); fd2["A1"] = np.random.default_rng(0).uniform(-1, 1, len(fd)); fd2["A2"] = np.random.default_rng(1).uniform(-1, 1, len(fd))
show("static dose outside range", lambda: SN({"hi": [5.0, 0.0], "z": [0.0, 0.0]}, "z").fit(fd2, continuous_treatment=["A1","A2"], **kw))
show("binary Y dose nodes, no regression_learner (GLM binomial outcome)", lambda: SN({"hi": [0.5, 0.0], "z": [0.0, 0.0]}, "z").fit(fd2, continuous_treatment=["A1","A2"], **kw))
# positivity: A2 all ones in A1==1
fp = frame.copy(); fp.loc[fp.A1 == 1, "A2"] = 1
show("structural positivity (A2=1 when A1=1)", lambda: SN().fit(fp, **kw))
# constant covariate feature -> collinear jacobian
show("constant feature", lambda: SN(bf={1: ["K"], 2: ["W1"]}).fit(frame.assign(K=1.0), **kw))
show("duplicated feature", lambda: SN(bf={1: ["W1", "W1c"], 2: ["W1"]}).fit(frame.assign(W1c=frame.W1), **kw))
# NaN covariate
fnan = frame.copy(); fnan.loc[3, "W1"] = np.nan
show("NaN in baseline covariate", lambda: SN().fit(fnan, **kw))
finf = frame.copy(); finf.loc[3, "W2"] = np.inf
show("inf in baseline covariate", lambda: SN().fit(finf, **kw))
fna = frame.copy(); fna["A1"] = fna["A1"].astype("Int64"); fna.loc[5, "A1"] = pd.NA
show("pd.NA in treatment", lambda: SN().fit(fna, **kw))
fst = frame.copy(); fst["A1"] = fst["A1"].map({0: "no", 1: "yes"}); fst["A2"] = fst["A2"].map({0: "no", 1: "yes"})
show("string treatment labels", lambda: SN({"always": "yes", "never": "no"}).fit(fst, **kw))
fb = frame.copy(); fb["A1"] = fb["A1"].astype(bool); fb["A2"] = fb["A2"].astype(bool)
show("boolean treatment", lambda: SN({"always": True, "never": False}).fit(fb, **kw))
fc = frame.copy(); fc["cat"] = pd.Categorical(np.random.default_rng(0).choice(list("abc"), len(fc)))
show("categorical baseline covariate", lambda: SN().fit(fc, outcome="Y", treatment=["A1","A2"], baseline=["W1","W2","cat"], time_varying=[[], ["L2"]]))
show("categorical feature", lambda: SN(bf={1: ["cat"], 2: ["W1"]}).fit(fc, outcome="Y", treatment=["A1","A2"], baseline=["W1","W2","cat"], time_varying=[[], ["L2"]]))
fdot = frame.rename(columns={"W1": "w.1", "W2": "w 2"})
show("dotted/spaced names", lambda: SN(bf={1: ["w.1"], 2: ["w.1", "A1"]}).fit(fdot, outcome="Y", treatment=["A1","A2"], baseline=["w.1","w 2"], time_varying=[[], ["L2"]]))
import polars as pl
show("polars input", lambda: SN().fit(pl.from_pandas(frame), **kw))
import pyarrow as pa
show("pyarrow.Table input", lambda: SN().fit(pa.Table.from_pandas(frame), **kw))
show("arrow-backed pandas", lambda: SN().fit(frame.convert_dtypes(dtype_backend="pyarrow"), **kw))
show("n=5 (< folds)", lambda: SN(n_folds=10).fit(frame.head(5), **kw))
show("1% treated at node 1", lambda: SN().fit(frame.assign(A1=(np.arange(len(frame)) < 4).astype(int)), **kw))
show("constant outcome", lambda: SN().fit(frame.assign(Y=0), **kw))
show("weights zero/negative", lambda: SN().fit(frame.assign(w=np.r_[0.0, -1.0, np.ones(len(frame)-2)]), weights="w", **kw))
show("clusters single giant", lambda: SN().fit(frame.assign(cid=0), id="cid", **kw))
show("clusters 10", lambda: SN().fit(frame.assign(cid=np.arange(len(frame)) % 10), id="cid", **kw))
show("p > n features", lambda: SN(bf={1: [f"z{j}" for j in range(30)], 2: ["W1"]}).fit(pd.concat([frame.head(25), pd.DataFrame(np.random.default_rng(0).normal(size=(25, 30)), columns=[f"z{j}" for j in range(30)])], axis=1), outcome="Y", treatment=["A1","A2"], baseline=["W1","W2"]+[f"z{j}" for j in range(30)], time_varying=[[], ["L2"]]))
# mutation check
orig = frame.copy(); SN().fit(frame, **kw); print("frame unmodified:", frame.equals(orig))
