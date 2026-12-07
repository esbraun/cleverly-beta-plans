"""X178 probe 10: the checks on edge inputs and path agreement (C2, C3 of the review's gaps).

Each case fits a binary-outcome point ATE and runs validate(), assess() and summaries; records
crashes, warnings emitted by assess(), and the influence() Kish count against a hand computation
(the weighted or cluster-summed curve where the fit has weights or clusters). Then path agreement:
assess() before and after save()/load(); assess(include_refits=True) under n_jobs 1 and 4.
"""
import os, tempfile, warnings
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
from cleverly import ATE, CausalStudy, PointTreatment, load
from cleverly.datasets import make_linear_ate

base, _ = make_linear_ate(n=1500, seed=4)
base["Y"] = (base["Y"] > base["Y"].median()).astype(int)
adj = ("W1", "W2", "W3", "W4")
rng = np.random.default_rng(0)

def run(label, frame, design, **kw):
    try:
        st = CausalStudy(frame, design=design)
        r = st.identify(ATE(**kw.pop("ate", {}))).estimate(outcome_learner=LogisticRegression(max_iter=2000), treatment_learner=LogisticRegression(max_iter=2000), random_state=0, **kw)
    except Exception as e:
        print(f"{label:28s} fit refused/raised {type(e).__name__}: {str(e)[:120]}"); return None
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        try:
            v = r.validate(); a = r.assess(); str(a.summary()); str(a.summary("full")); a.to_frame(); str(v.summary())
            inf = r.diagnostics.influence(); row = inf.rows[0]
            est = next(iter(r.estimates.values())); d = np.asarray(est.influence_curve, float)
            cl = r.data.cluster
            if cl is not None:
                d = pd.Series(d).groupby(np.asarray(cl)).sum().to_numpy()
            d = d - d.mean(); kish = (d**2).sum()**2 / (d**4).sum()
            status = a.to_frame().set_index("check")["status"].to_dict()
            print(f"{label:28s} ok | eq {status.get('score_equations')} | overlap {status.get('support')} | models {status.get('nuisance_models')} | kish lib {row.kish:.1f} hand {kish:.1f} | assess warnings {len(caught)}")
        except Exception as e:
            print(f"{label:28s} CHECK RAISED {type(e).__name__}: {str(e)[:200]}")
    return r

d = PointTreatment(outcome="Y", treatment="A", adjustment=adj)
r0 = run("plain", base, d)
f = base.copy(); f["w"] = rng.uniform(0.2, 5, len(f)); run("sampling weights", f, PointTreatment(outcome="Y", treatment="A", adjustment=adj, weights="w"))
f = base.copy(); f["cl"] = np.repeat(np.arange(150), 10); run("150 clusters of 10", f, PointTreatment(outcome="Y", treatment="A", adjustment=adj, cluster="cl"))
f = base.copy(); f["A"] = 0; idx = rng.choice(len(f), 15, replace=False); f.loc[idx, "A"] = 1; run("1% treated", f, d)
f = base.copy(); f["Y"] = 0; f.loc[f.index[:3], "Y"] = 1; run("near-constant outcome", f, d)
f = base.copy(); f["A"] = (f["W1"] > 0).astype(int); run("perfect separation", f, d)
f = base.rename(columns={"W1": "w.one", "W2": "w two"}); f["A"] = f["A"].map({0: "control", 1: "treated"})
run("string arms, dotted names", f, PointTreatment(outcome="Y", treatment="A", adjustment=("w.one", "w two", "W3", "W4")), ate={"reference": "control"})

# path agreement
with tempfile.TemporaryDirectory() as tmp:
    p = os.path.join(tmp, "r.joblib"); r0.save(p); back = load(p)
    a, b = r0.assess().to_frame(), back.assess().to_frame()
    print("save/load: assess() frames equal:", a[["check", "status", "detail"]].equals(b[["check", "status", "detail"]]))
st = CausalStudy(base, design=d)
def refits(n_jobs):
    r = st.identify(ATE()).estimate(outcome_learner=LogisticRegression(max_iter=2000), treatment_learner=LogisticRegression(max_iter=2000), random_state=0, n_jobs=n_jobs)
    return r.assess(include_refits=True).report("refute").to_frame()
print("assess(include_refits=True) refute table n_jobs=1 vs 4 equal:", refits(1).equals(refits(4)))
