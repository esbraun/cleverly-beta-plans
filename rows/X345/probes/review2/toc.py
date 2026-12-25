import warnings,sys,numpy as np,pandas as pd
warnings.filterwarnings("ignore")
from sklearn.linear_model import LinearRegression as Lin, LogisticRegression as Log
import cleverly as c
# arm 0: ordinary spread in the top 80% of the score; in the bottom 20% a rare large cost only.
s0,R=map(int,sys.argv[1:]); n=600; k=0; cov={}
for s in range(s0,s0+R):
    rng=np.random.default_rng(s); U=rng.permutation(n)/n; V=rng.binomial(1,.5,n);A=rng.binomial(1,.5,n)
    low=U<.2
    y0=np.where(low,np.where(rng.random(n)<.01,rng.gamma(4,250,n),0.),rng.normal(10,2,n))
    y1=np.where(low,rng.normal(10,2,n),rng.normal(13,2,n))
    Y=np.where(A==1,y1,y0)      # tau: 0 at the bottom (10-10), 3 above
    order=np.argsort(-U); top=np.zeros(n,bool); top[order[:480]]=True
    if np.unique(Y[(A==0)&~top]).size>1: continue
    assert np.unique(Y[(A==0)&top]).size>1
    d=pd.DataFrame(dict(U=U,V=V,low=low.astype(float),A=A,Y=Y)); k+=1
    st=c.CausalStudy(d,design=c.PointTreatment(outcome="Y",treatment="A",adjustment=["U","V","low"]))
    r=st.identify(c.ConditionalContrast(c.bases.Modifiers(["V"]),model=c.bases.Linear(["V"]))).targeting_curve("U",computed_from=["U"],score_kind="external",outcome_learner=Lin(),treatment_learner=Log(),random_state=s,n_folds=2,q_bounds=(-50,3100),n_half_samples=200)
    t=r.to_frame()
    for _,x in t.iterrows():
        key=(x.quantity,round(x.q,2)); 
        truth={("toc",.8):3-2.4,("toc",.5):3-2.4,("group_effect",1.):0.,("group_effect",.2):3.,("gain",.8):2.4}.get(key)
        if truth is None: continue
        cov.setdefault(key,[]).append((x.lower<=truth<=x.upper,x.status,x.estimate,x.std_error))
print("draws: arm 0 constant in the bottom 20%, varying in the top 80%:",k)
for key,v in cov.items(): print(key,"coverage",np.mean([a[0] for a in v]).round(3),"supported",sum(a[1]=="supported" for a in v),"of",len(v),"mean est",np.mean([a[2] for a in v]).round(3),"mean se",np.mean([a[3] for a in v]).round(3))
