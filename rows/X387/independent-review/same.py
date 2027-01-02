import os,sys,pickle,warnings
for k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS"): os.environ[k]="1"
warnings.filterwarnings("ignore"); sys.path.insert(0,sys.argv[1]+"/src")
import numpy as np,pandas as pd,cleverly
assert cleverly.__file__.startswith(sys.argv[1])
from cleverly.estimators.tmle import TMLE
from cleverly.interventions import Rule,Static
from cleverly.longitudinal import LTMLE,DynamicRegimen
from sklearn.linear_model import LinearRegression,LogisticRegression
out={}
def rec(key,r):
    for k,e in r.estimates.items():
        out[key,k]=(e.psi,e.variance,e.inference,e.support.label,e.std_error if e.supplies_inference else None,e.ci if e.supplies_inference else None,bool(e._level_hits))
for i in range(int(sys.argv[2]),int(sys.argv[3])):
    g=np.random.default_rng([38,i]); n=int(g.choice([80,300,1000])); q=float(g.choice([.02,.1,.5])); p=float(g.choice([.01,.3,.98]))
    w=g.uniform(size=n); a=g.binomial(1,.4,n); l=g.binomial(1,.5,n); b=g.binomial(1,.4,n); y=g.binomial(1,np.where((b==1)&(w>1-q),p,.4))
    f=pd.DataFrame(dict(W=w,A=a,L=l,B=b,Y=y)); f["H"]=g.choice([0.,1.,5.],n) if i%3==0 else 1.; f["G"]=np.arange(n)//2
    kw=dict(weights="H") if i%3==0 else {}
    if i%7==0: kw["id"]="G"
    R=lambda k:DynamicRegimen("rule",(1,lambda h:(h["W"]>1-q).astype(float)) if k==2 else (lambda h:(h["W"]>1-q).astype(float),),rule_kind="known")
    try:
        rec((i,"L2"),LTMLE({"never":(0,0),"rule":R(2)},reference="never",outcome_learner=LinearRegression(),treatment_learner=LogisticRegression(),n_folds=1+4*(i%2),random_state=1).fit(f,outcome="Y",treatment=["A","B"],baseline=["W"],time_varying=[[],["L"]],**kw))
    except Exception as e: out[i,"L2"]=type(e).__name__
    try:
        rec((i,"P"),TMLE(interventions=[Rule(lambda d:(d["W"]>1-q).astype(int),name="rule",rule_kind="known"),Static(0)],outcome_learner=LogisticRegression(),treatment_learner=LogisticRegression(),cross_fit=bool(i%2),random_state=1).fit(f,outcome="Y",treatment="B",covariates=["W"],**kw).single())
    except Exception as e: out[i,"P"]=type(e).__name__
pickle.dump(out,open(sys.argv[4],"wb"))
