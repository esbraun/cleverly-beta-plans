"""X165 p04: BlipProjection doc example, path agreement, invariances, refusals, C3 edges."""
import warnings, tempfile, os, time
import numpy as np, pandas as pd
import cleverly
from cleverly.datasets import make_longitudinal
from cleverly.learners import GLM
from cleverly.longitudinal import BlipProjection
warnings.simplefilter("ignore")
frame, _ = make_longitudinal(n=300, seed=3, censoring=False)
kw = dict(outcome="Y", treatment=["A1", "A2"], baseline=["W1", "W2"], time_varying=[[], ["L2"]])
def BP(**o):
    a = dict(features={1: ["W1"], 2: ["L2", "A1"]}, outcome_learner=GLM(family="binomial"),
             treatment_learner=GLM(family="binomial"), n_folds=2, random_state=0)
    a.update(o); return BlipProjection(**a)
r = BP().fit(frame, **kw)
print(r.summary()); print(r.blip(2))
f = r.to_frame(); base = f["psi"].to_numpy()
print(f[["estimand", "psi", "std_err", "support"]].to_string())
r2 = BP().fit(frame, **kw); print("repeat:", np.abs(r2.to_frame()["psi"].to_numpy() - base).max())
with tempfile.TemporaryDirectory() as d:
    p = os.path.join(d, "r.pkl"); r.save(p); rl = cleverly.load(p)
    print("save/load:", np.abs(rl.to_frame()["psi"].to_numpy() - base).max())
r4 = BP(n_jobs=4).fit(frame, **kw); print("n_jobs=4:", np.abs(r4.to_frame()["psi"].to_numpy() - base).max())
from cleverly.longitudinal import blip_projection
try:
    r5 = blip_projection(frame, features={1: ["W1"], 2: ["L2", "A1"]}, outcome_learner=GLM(family="binomial"),
                         treatment_learner=GLM(family="binomial"), n_folds=2, random_state=0, **kw)
    print("blip_projection == class:", np.abs(r5.to_frame()["psi"].to_numpy() - base).max())
except Exception as e:
    print("blip_projection one-call:", type(e).__name__, str(e)[:200])
def gl(fr, **o): return BP(n_folds=1, **o).fit(fr, **kw).to_frame()["psi"].to_numpy()
b1 = gl(frame)
print("row order:", np.abs(gl(frame.sample(frac=1, random_state=1)) - b1).max())
print("col order:", np.abs(gl(frame[frame.columns[::-1]]) - b1).max())
fi = frame.copy(); fi.index = fi.index * 7 + 1000; print("index:", np.abs(gl(fi) - b1).max())
f32 = frame.copy(); f32[["W1", "W2", "L2"]] = f32[["W1", "W2", "L2"]].astype("float32"); print("float32:", np.abs(gl(f32) - b1).max())
import polars as pl, pyarrow as pa
print("polars:", np.abs(gl(pl.from_pandas(frame)) - b1).max())
print("pyarrow:", np.abs(gl(pa.Table.from_pandas(frame)) - b1).max())
fs = frame.copy(); fs["A1"] = fs.A1.map({0: "no", 1: "yes"}); fs["A2"] = fs.A2.map({0: "no", 1: "yes"})
try: print("string labels:", BP(n_folds=1).fit(fs, **kw).to_frame()[["estimand", "psi"]].head(3).to_dict("records"))
except Exception as e: print("string labels:", type(e).__name__, str(e)[:200])
print("frame unmodified:", frame.equals(make_longitudinal(n=300, seed=3, censoring=False)[0]))

def show(tag, fn):
    t = time.time()
    try:
        x = fn(); print(f"{tag:50s} FIT ({time.time()-t:.1f}s)", x.to_frame()["support"].iloc[0])
    except Exception as e:
        print(f"{tag:50s} {type(e).__name__} [{getattr(getattr(e,'refusal',None),'reason',None)}] ({time.time()-t:.1f}s): {str(e)[:220]}")
show("link=logit", lambda: BP(link="logit").fit(frame, **kw))
show("msm=", lambda: BP(msm=1).fit(frame, **kw))
show("regimens=", lambda: BP(regimens={"a": 1}).fit(frame, **kw))
show("feature reads node treatment (node2 A2)", lambda: BP(features={1: ["W1"], 2: ["A2"]}).fit(frame, **kw))
show("feature reads later covariate (node1 L2)", lambda: BP(features={1: ["L2"], 2: ["W1"]}).fit(frame, **kw))
show("weights= no kind", lambda: BP(weights=lambda t, h: np.ones(len(h))).fit(frame, **kw))
show("weights negative", lambda: BP(weights=lambda t, h: -np.ones(len(h)), weights_kind="known").fit(frame, **kw))
show("weights known OK", lambda: BP(weights=lambda t, h: 1 + 0 * np.asarray(h["W1"], float), weights_kind="known").fit(frame, **kw))
show("horizons= end of study", lambda: BP(horizons=[2]).fit(frame, **kw))
show("nodes=[2] only", lambda: BP(nodes=[2], features={2: ["L2", "A1"]}).fit(frame, **kw))
show("nodes=['A2'] by name", lambda: BP(nodes=["A2"], features={"A2": ["L2"]}).fit(frame, **kw))
show("reference={1: 1}", lambda: BP(reference={1: 1, 2: 0}).fit(frame, **kw))
show("reference level absent", lambda: BP(reference={1: 5}).fit(frame, **kw))
show("held treatment", lambda: BP().fit(frame, outcome="Y", treatment="A1", baseline=["W1", "W2"], time_varying=[[], ["L2"]]))
show("continuous node", lambda: BP(outcome_learner=GLM()).fit(frame.assign(A2=np.random.default_rng(0).normal(size=len(frame))), continuous_treatment=["A2"], **kw))
show("constant feature declared baseline", lambda: BP(features={1: ["K"], 2: ["W1"]}).fit(frame.assign(K=1.0), outcome="Y", treatment=["A1","A2"], baseline=["W1","W2","K"], time_varying=[[], ["L2"]]))
show("categorical feature declared baseline", lambda: BP(features={1: ["cat"], 2: ["W1"]}).fit(frame.assign(cat=pd.Categorical(np.random.default_rng(0).choice(list("abc"), len(frame)))), outcome="Y", treatment=["A1","A2"], baseline=["W1","W2","cat"], time_varying=[[], ["L2"]]))
show("n=8 < folds", lambda: BP(n_folds=10).fit(frame.head(8), **kw))
show("constant outcome", lambda: BP().fit(frame.assign(Y=0), **kw))
show("clusters 10", lambda: BP().fit(frame.assign(c=np.arange(len(frame)) % 10), id="c", **kw))
show("weights obs w", lambda: BP().fit(frame.assign(w=np.random.default_rng(0).uniform(0.5, 2, len(frame))), weights="w", **kw))
show("NaN baseline", lambda: BP().fit(frame.assign(W1=frame.W1.where(frame.index != 3)), **kw))
show("refute()", lambda: r.refute())
show("check refusal of sensitivity e_value", lambda: r.sensitivity.e_value())
