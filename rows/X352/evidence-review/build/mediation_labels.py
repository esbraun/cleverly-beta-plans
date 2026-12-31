import sys,warnings;warnings.simplefilter("ignore")
sys.path.insert(0,".")
import numpy as np,pandas as pd,re
import tests.studies.policy_ratio_interval as S
from cleverly.data.mediation_data import MediationData
from cleverly.estimators.mediation import MediationTMLE
from cleverly.interventions import Incremental
from sklearn.linear_model import LogisticRegression as LR
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures as PF
n,g,m0,m1,y0,y1,K,N=[float(x) for x in sys.argv[1:9]];n=int(n);K=int(K);N=int(N)
L=lambda:make_pipeline(PF(2,interaction_only=True),LR(C=1e4,max_iter=500))
rows=[]
for i in range(N):
    rng=np.random.default_rng([990352,i]);w=rng.binomial(1,.5,n);a=rng.binomial(1,g,n);z=rng.binomial(1,.4+.2*a);m=rng.binomial(1,np.where(a,m1,m0));y=rng.binomial(1,np.where(m,y1,y0))
    d=MediationData.from_design(pd.DataFrame(dict(W=w,A=a,Z=z,M=m,Y=y)).astype(float),outcome="Y",treatment="A",covariates=["W"],mediators=["M"],confounder="Z",family="binomial")
    hi,lo=y0+(y1-y0)*m1,y0+(y1-y0)*m0
    for sc in ("ratio","difference","inc"):
        o=dict(functional="incremental",interventions=[Incremental(2.0)]) if sc=="inc" else dict(scale=sc)
        r=MediationTMLE(outcome_learner=L(),treatment_learner=LR(C=1e4),intermediate_learner=L(),mediated_treatment_learner=L(),mediated_intermediate_learner=L(),pseudo_learner=S._px(),n_folds=K,random_state=i,**o).fit(d)
        for k,e in r.estimates.items():
            if k.startswith("iie"): t=hi/lo if sc=="ratio" else hi-lo
            elif k.startswith("de_"): t=0.
            else: continue
            q=S._read(e,t);rows.append((sc,e.support.label,q["covered"],q["today_covered"],q["length"]/q["today_length"],"5 folds" in e.support.reason,"near the edge" in e.support.reason,"No study covers" in e.support.reason))
D=pd.DataFrame(rows,columns="read label cov today len folds edge floor".split())
print(sys.argv[1:]);print(D.groupby(["read","label"]).agg(n=("cov","size"),cov=("cov","mean"),today=("today","mean"),len=("len","mean"),edge=("edge","mean")).round(3))
