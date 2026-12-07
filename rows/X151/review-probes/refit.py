import sys, time, resource, warnings; warnings.simplefilter("ignore")
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression, LinearRegression
from cleverly import ATE, CausalStudy, PointTreatment, ReplicateDesign, Inference
n, p, G = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
rng = np.random.default_rng(0)
W = rng.normal(size=(n, p)); A = rng.binomial(1, 1/(1+np.exp(-0.3*W[:,0])))
Y = A + W[:, :5].sum(1) + rng.normal(size=n)
f = pd.DataFrame(W, columns=[f"W{j}" for j in range(p)]); f["A"]=A; f["Y"]=Y; f["w"]=rng.lognormal(0,0.3,n)
psu = np.arange(n) % G; f["psu"] = psu
cols = {f"r{g}": f["w"].to_numpy()*np.where(psu==g, 0.0, G/(G-1)) for g in range(G)}
f = pd.concat([f, pd.DataFrame(cols)], axis=1)
st = CausalStudy(f, design=PointTreatment(outcome="Y", treatment="A", adjustment=tuple(f"W{j}" for j in range(p)), weights="w", cluster="psu", replicates=ReplicateDesign(columns=tuple(cols), type="JK1")))
kw = dict(outcome_learner=LinearRegression(), treatment_learner=LogisticRegression(max_iter=1000), cross_fit=False, random_state=0, outcome_by_arm=True)
for mode in ("linearized", "refit"):
    try:
        pf = st.identify(ATE()).planned_fits(replicate_variance=mode, **kw)
    except Exception as e:
        pf = repr(e)[:200]
    t = time.time()
    try:
        r = st.estimate(ATE(), replicate_variance=mode, **kw); out = (r["ate"].psi, r["ate"].std_error)
    except Exception as e:
        out = repr(e)[:300]
    print(mode, "planned", pf, "wall %.1f s" % (time.time()-t), out, "maxrss GB %.2f" % (resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1e6), flush=True)
