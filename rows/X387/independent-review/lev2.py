"""Point rule means: what the restored mean drops against the same fit without the level check."""
import os
for k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS"): os.environ[k]="1"
import sys,warnings; warnings.filterwarnings("ignore"); sys.path.insert(0,os.environ.get("LIB","/home/user/x387"))
import numpy as np
from multiprocessing import Pool
from tests.canonical.level_means.study import *
LAWS=[(60,.3,.02,.3,.4,None),(120,.15,.02,.3,.4,None),(200,.1,.02,.3,.2,None),(400,.1,.02,.3,.9,None),(1000,.02,.02,.3,.95,None),(1000,.02,.005,.4,.4,None),(400,.02,.005,.4,.4,40.)]
def go(t):
    j,i=t; n,q,p,o,ga,wt=LAWS[j]; g=np.random.default_rng([91,j,i])
    w=g.uniform(size=n); a=g.binomial(1,ga,n); y=g.binomial(1,np.where((a==1)&(w>1-q),p,o)); f=pd.DataFrame(dict(W=w,A=a,Y=y)); kw={}
    if not flat(f,q): return
    if wt: f["H"]=1.; f.loc[f.index[(f.W<.5)&(f.A==0)][:1],"H"]=wt; kw=dict(weights="H")
    def run(off):
        old=TMLE._check_levels; TMLE._check_levels=not off
        try: return TMLE(interventions=[Rule(lambda d:(d["W"]>1-q).astype(int),name="rule",rule_kind="known"),Static(0)],outcome_learner=LogisticRegression(),treatment_learner=LogisticRegression(),cross_fit=False,random_state=1).fit(f,outcome="Y",treatment="A",covariates=["W"],**kw).single().estimates["ey_regime[rule]"]
        finally: TMLE._check_levels=old
    try: a_,b=run(True),run(False)
    except Exception as e: return
    if not b.supplies_inference or b._level_source is None or not a_.supplies_inference: return (j,0,0,0,0,0,0,0)
    T=q*p+(1-q)*o
    return (j,1,a_.std_error/b._before_level.std_error,b.std_error/a_.std_error,a_.inference!="influence_curve",b.inference!="influence_curve",b.ci[0]<=a_.ci[0] and a_.ci[1]<=b.ci[1],b.support.label=="supported")
if __name__=="__main__":
    with Pool(4) as p: r=np.array([x for x in p.map(go,[(j,i) for j in range(len(LAWS)) for i in range(120)],chunksize=5) if x],float)
    print("law n flagged | restored | leverage factor (mean,max) | SE new/corrected ordinary (min) | sparse caution ordinary, restored | contains ordinary | restored 'supported' and ordinary cautioned")
    for j,l in enumerate(LAWS):
        x=r[r[:,0]==j]; k=x[x[:,1]==1]
        if len(k): print(l,len(x),len(k),k[:,2].mean().round(3),k[:,2].max().round(3),k[:,3].min().round(3),k[:,4].mean().round(2),k[:,5].mean().round(2),k[:,6].mean().round(3),((k[:,4]==1)&(k[:,7]==1)).sum())
        else: print(l,len(x),0)
