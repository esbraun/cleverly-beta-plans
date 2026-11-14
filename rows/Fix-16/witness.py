import numpy as np, pandas as pd, warnings
warnings.simplefilter("ignore")
from sklearn.linear_model import LogisticRegression
from cleverly.estimators import TMLE, DRTMLE
from tests.unit import _known_mechanism_support as law
from tests.unit._natural_course_support import NeverFit
f = law.point_frame(2)
def truth(fr, wcol):
    # tilted-law parameters: P_w(W) and E_w[Y|A,W] by enumeration on rows
    out={}
    for a in (0.0,1.0):
        tot=0; 
        for cell,g in fr.groupby(["W1","W2"]):
            pw = g[wcol].sum()/fr[wcol].sum()
            ga = g[g.A==a]
            q = (ga[wcol]*ga.Y).sum()/ga[wcol].sum()
            tot += pw*q
        out[a]=tot
    return out[1]-out[0]
for label, w in [("W only", f.wt), ("A-dep", f.wt*(1+f.A)), ("A,Y-dep", f.wt*(1+f.A)*(1+2*f.Y)), ("Y-dep", f.wt*(1+2*f.Y))]:
    fr=f.copy(); fr["w2"]=w
    t=truth(fr,"w2")
    res={}
    for name,tl,kw in [("known", NeverFit(), dict(treatment_probabilities={0.0:"p0",1.0:"p1"})),
                       ("estimated", law.FixedMechanism(2) if False else None, {})]:
        if name=="estimated":
            # saturated logistic for g on cells: one-hot cells
            continue
        r = TMLE(outcome_learner=LogisticRegression(max_iter=1000), treatment_learner=tl, cross_fit=False, simultaneous=False, random_state=0, estimands=("ate",)).fit(fr, outcome="Y", treatment="A", covariates=["W1","W2"], weights="w2", **kw).single()
        est = r.estimates["ate"]
        res[name]=(est.psi, est.variance**0.5)
    print(f"{label:8s} truth={t:.6f} known psi={res['known'][0]:.6f} bias={res['known'][0]-t:+.6f} se={res['known'][1]:.4f}")
print("--- with g_w = g0 m / sum g0 m, m true")
for label, w in [("A-dep", f.wt*(1+f.A)), ("A,Y-dep", f.wt*(1+f.A)*(1+2*f.Y)), ("Y-dep", f.wt*(1+2*f.Y))]:
    fr=f.copy(); fr["w2"]=w; t=truth(fr,"w2")
    m = fr.groupby(["W1","W2","A"])["w2"].transform("mean")
    fr["m"]=m
    mm = fr.groupby(["W1","W2","A"])["m"].first().unstack()
    cellm = fr[["W1","W2"]].merge(mm.reset_index(), on=["W1","W2"], how="left")
    m0, m1 = cellm[0.0].values, cellm[1.0].values
    g1 = fr.p1.values*m1/(fr.p0.values*m0+fr.p1.values*m1)
    fr["q1"]=g1; fr["q0"]=1-g1
    r = TMLE(outcome_learner=LogisticRegression(max_iter=1000), treatment_learner=NeverFit(), cross_fit=False, simultaneous=False, random_state=0, estimands=("ate",)).fit(fr, outcome="Y", treatment="A", covariates=["W1","W2"], weights="w2", treatment_probabilities={0.0:"q0",1.0:"q1"}).single()
    print(label, t, r.estimates["ate"].psi - t)
