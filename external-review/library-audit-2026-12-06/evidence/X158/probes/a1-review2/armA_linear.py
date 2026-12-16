import numpy as np, pandas as pd, warnings, sys, json
warnings.simplefilter("ignore")
from oracle_fit_lib import *
start,count=int(sys.argv[1]),int(sys.argv[2]); arm=sys.argv[3]
out=open(f"lin_{arm}_{start}.jsonl","w")
for seed in range(start,start+count):
    n=2000; rng=np.random.default_rng(seed)
    w1=rng.normal(size=n); w2=rng.binomial(1,.4,n).astype(float); m=2.5+0.6*w1-0.5*w2; a=m+rng.normal(size=n)
    y=rng.binomial(1,Qf(a,w1,w2)).astype(float); f=pd.DataFrame(dict(W1=w1,W2=w2,A=a,Y=y))
    e=bin_edges(a,default_density_bins(n))
    learner=OracleHazard(edges=e) if arm=="a" else hazard_learner(2)
    try:
        r=DoseResponseTMLE(C,outcome_learner=OracleQ(),treatment_learner=learner,random_state=seed,fluctuation="linear").fit(f,outcome="Y",treatment="A",covariates=["W1","W2"])
    except Exception as x:
        out.write(json.dumps({"seed":seed,"err":repr(x)[:200]})+"\n"); continue
    fr=r.to_frame()
    out.write(json.dumps({"seed":seed,"rows":[dict(h=row.bandwidth,a0=row.dose,psi=row.psi,se=row.std_err,lo=row.ci_lower,hi=row.ci_upper,kish=row.kish,sup=str(row.support)) for _,row in fr.iterrows()]})+"\n"); out.flush()
