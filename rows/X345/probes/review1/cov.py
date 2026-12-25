import warnings,sys,numpy as np,pandas as pd
warnings.filterwarnings("ignore")
from sklearn.linear_model import LinearRegression as Lin, LogisticRegression as Log
import cleverly as c
s0,R=map(int,sys.argv[1:]); n=600; k=0; cov={}
for s in range(s0,s0+R):
    rng=np.random.default_rng(s); W=rng.normal(size=n);V=rng.binomial(1,.5,n);A=rng.binomial(1,.5,n)
    rare=np.where(rng.random(n)<.002,rng.gamma(4,250,n),0.); Y=100+np.where(A==1,rng.gamma(2,2.5,n),rare)
    if np.unique(Y[A==0]).size>1: continue
    d=pd.DataFrame(dict(W=W,V=V,A=A,Y=Y,s=.3*W+V)); k+=1
    st=c.CausalStudy(d,design=c.PointTreatment(outcome="Y",treatment="A",adjustment=["W","V"]))
    r=st.identify(c.ConditionalContrast(c.bases.Modifiers(["V"]),model=c.bases.Linear(["V"]))).targeting_curve("s",computed_from=["W","V"],score_kind="external",outcome_learner=Lin(),treatment_learner=Log(),random_state=s,n_folds=2,q_bounds=(0,3100),n_half_samples=200)
    t=r.to_frame() if not isinstance(getattr(r,"estimates",None),pd.DataFrame) else r.estimates
    for _,x in t.iterrows():
        truth={"toc":0.,"gain":3*x.q,"group_effect":3.,"autoc":0.,"qini":0.}.get(x.quantity)
        if truth is None or x.quantity in("toc","gain") and x.q not in(.5,1.): continue
        key=(x.quantity,x.q); cov.setdefault(key,[]).append((x.lower<=truth<=x.upper,x.status))
print("constant-arm draws",k)
for key,v in cov.items(): print(key,"coverage",np.mean([a for a,_ in v]).round(3),"supported",sum(b=="supported" for _,b in v),"of",len(v))
