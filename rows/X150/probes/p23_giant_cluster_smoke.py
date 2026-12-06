"""Smoke (alarm only, X151 surface): rows iid, but `cluster=` declares one cluster holding 90% of
rows plus singletons. The cluster-robust variance then sees the giant cluster's sum as minus
the singletons' sum. Coverage of the ATE against truth."""
import warnings, sys, json, numpy as np
warnings.filterwarnings("ignore")
from sklearn.linear_model import LogisticRegression
from cleverly import CausalStudy, PointTreatment, ATE
from _law import *
rng=np.random.default_rng(123); Wt=rng.normal(size=(1_000_000,P)); truth=(Q_bin(1,Wt)-Q_bin(0,Wt)).mean()
n=int(sys.argv[1]); R=int(sys.argv[2]); cf=sys.argv[3]=="cf"; share=float(sys.argv[4])
cov=[];lab=[];err=0
for rep in range(R):
    d=draw(n,50_000+rep); k=int(n*share); d["cl"]=0; d.loc[d.index[k:],"cl"]=np.arange(1,n-k+1)
    try:
        r=CausalStudy(d,design=PointTreatment(outcome="Y",treatment="A",adjustment=COV,cluster="cl")).identify(ATE(reference=0)).estimate(outcome_learner=LogisticRegression(max_iter=1000),treatment_learner=LogisticRegression(max_iter=1000),random_state=rep,cross_fit=cf)
        e=r["ate"]; cov.append(e.ci[0]<=truth<=e.ci[1]); lab.append(e.support.label)
    except Exception as ex:
        err+=1
        if err<2: print(type(ex).__name__,str(ex)[:300])
print(f"n={n} share={share} cf={cf}: reps {len(cov)} errors {err} coverage {np.mean(cov):.3f} labels {set(lab)}")
