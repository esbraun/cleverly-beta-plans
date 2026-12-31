import numpy as np, pandas as pd, warnings, sys, time, collections, traceback
warnings.filterwarnings("ignore")
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from cleverly.estimators import TMLE, DRTMLE
from cleverly.validation import interval_check as ic
log=collections.Counter(); real=ic.recordable; cur=[None]
def rec(e):
    ok=real(e)
    log[("ok" if ok else "FATAL",cur[0][0],type(e).__name__,str(e)[:170] if not ok else str(e)[:60])]+=1
    return True
ic.recordable=rec
t0=time.time(); seed=int(sys.argv[1]); fits=0; ref=collections.Counter(); keyerr=0
confs=[("in",TMLE,dict(cross_fit=False)),("arm",TMLE,dict(cross_fit=False,outcome_by_arm=True)),("cf",TMLE,dict(cross_fit=True,n_folds=5)),
("cv",TMLE,dict(cross_fit=True,n_folds=5,cv_evaluation=True)),("fold",TMLE,dict(cross_fit=True,n_folds=5,targeting_scheme="fold")),("rep",TMLE,dict(cross_fit=True,n_folds=5,repeats=2)),
("dr",DRTMLE,dict(cross_fit=True,n_folds=5)),("drin",DRTMLE,dict(cross_fit=False))]
while time.time()-t0<75:
    seed+=4; r=np.random.default_rng(seed); nm,C,o=confs[(seed//4)%len(confs)]
    n=int(r.integers(60,300)); K=2 if r.random()<.65 else 3
    x=r.normal(size=n); rare=r.choice([.03,.06,.12]); A=(r.random(n)<rare*np.exp(.5*x)).astype(int)
    if K==3: A=np.where(A==1,2,r.integers(0,2,n))
    Y=r.binomial(1,r.choice([.04,.3,.6]),n)
    decl=r.random()<.25 and K==2; kw={}
    o=dict(o,outcome_learner=LogisticRegression() if r.random()<.8 else DecisionTreeClassifier(min_samples_leaf=5),random_state=seed)
    if decl: kw["treatment_probabilities"]=np.full(n,.12)
    else:o["treatment_learner"]=LogisticRegression()
    if C is DRTMLE and K==3: continue
    cur[0]=(nm+("+decl" if decl else "")+str(K),)
    e=[("ate",),("att",),("rr",),("ey",),("or",),("ate","att","atc","rr","or","ey")][int(r.integers(6))]
    if C is DRTMLE: e=("ate",) 
    try: f=C(estimands=e,**o).fit(pd.DataFrame(dict(X=x,A=A,Y=Y)),outcome="Y",treatment="A",covariates=["X"],**kw).single()
    except Exception as ex: ref[(nm,"fit:"+str(ex)[:60])]+=1; continue
    name=list(f.estimates)[int(r.integers(len(f.estimates)))]
    q=ic.interval_check_refusal(f,name)
    if q: ref[(nm,q.condition[:60])]+=1; continue
    try: c=ic.check_interval(f,name,n_draws=6,random_state=seed); c.summary(); c.to_frame(); fits+=1
    except Exception as ex: log[("CRASH",cur[0][0],type(ex).__name__,traceback.format_exc()[-300:])]+=1
print("checks",fits); [print(k,v) for k,v in sorted(log.items(),key=str)]
print("REF"); [print(k,v) for k,v in ref.most_common(8)]
