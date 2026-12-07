import numpy as np, pandas as pd, warnings
from sklearn.linear_model import LogisticRegression
from cleverly import ATE, CaseControl, CausalStudy, PointTreatment
import sys, cleverly.validation.refute; R=sys.modules["cleverly.validation.refute"]
warnings.simplefilter("ignore")
rng=np.random.default_rng(3); N=40000
M=rng.integers(0,3,N); W=rng.normal(size=N)+0.3*M; A=rng.binomial(1,1/(1+np.exp(-(W-0.2))))
Y=rng.binomial(1,1/(1+np.exp(-(-3+0.7*A+0.8*W+0.3*M))))
pop=pd.DataFrame(dict(M=M,W=W,A=A,Y=Y)); qm={m:float(pop.Y[pop.M==m].mean()) for m in range(3)}
cases=pop[pop.Y==1].sample(300,random_state=1); rows=[]
for s,(i,c) in enumerate(cases.iterrows()):
    rows.append({**c.to_dict(),"set":s})
    ctr=pop[(pop.Y==0)&(pop.M==c.M)].sample(2,random_state=s)
    for _,r in ctr.iterrows(): rows.append({**r.to_dict(),"set":s})
df=pd.DataFrame(rows)
cc=CaseControl(matched_set="set",matched_on="M",prevalence_given_match=qm)
fit=CausalStudy(df,design=PointTreatment(outcome="Y",treatment="A",adjustment=("M","W"),case_control=cc)).estimate(ATE(),outcome_learner=LogisticRegression(),treatment_learner=LogisticRegression(),cross_fit=False,random_state=0)
print("ate",fit["ate"].psi)
p=fit.diagnostics.refute(tests=("placebo",),random_state=1)["placebo"]; print("fixed",np.mean(p.values),p.statistic)
fit2=CausalStudy(df,design=PointTreatment(outcome="Y",treatment="A",adjustment=("M","W"),case_control=cc)).estimate(ATE(),outcome_learner=LogisticRegression(),treatment_learner=LogisticRegression(),random_state=0)
p=fit2.diagnostics.refute(tests=("placebo",),random_state=1)["placebo"]; print("fixed xfit",np.mean(p.values),p.statistic)
