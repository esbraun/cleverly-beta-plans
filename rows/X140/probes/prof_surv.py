import cProfile,pstats,sys,time,warnings,io
import numpy as np, pandas as pd
warnings.filterwarnings("ignore")
from sklearn.linear_model import LogisticRegression
from cleverly.longitudinal import LongitudinalData, SurvivalCTMLE
n,w,T=map(int,sys.argv[1:4]); rng=np.random.default_rng(0)
W=rng.normal(size=(n,w)); W[:,w//2:]=(W[:,w//2:]>0)
b=np.r_[.5,-.4,np.zeros(w-2)]
A=rng.binomial(1,1/(1+np.exp(-W@b)))
h=1/(1+np.exp(3-.5*(W@b)+.4*A)); c=1/(1+np.exp(3.5-.4*(W@b)-.2*A))
ev=np.full(n,T); d=np.zeros(n,int); alive=np.ones(n,bool)
for k in range(1,T+1):
    C=alive&(rng.random(n)<c)&(k>1); ev[C]=k-1; alive&=~C
    E=alive&(rng.random(n)<h); ev[E]=k; d[E]=1; alive&=~E
df=pd.DataFrame(W,columns=[f"W{i}" for i in range(w)]); df["time"]=ev.astype(float); df["event"]=d; df["A"]=A
data=LongitudinalData.from_time_to_event(df,time="time",event="event",treatment="A",baseline=[f"W{i}" for i in range(w)])
e=SurvivalCTMLE({"a1":1,"a0":0},reference="a0",outcome_learner=LogisticRegression(),horizons=[T//2],selection_folds=2,random_state=0)
pr=cProfile.Profile(); t=time.time(); pr.enable(); r=e.fit(data); pr.disable(); print("wall",time.time()-t)
s=io.StringIO(); pstats.Stats(pr,stream=s).sort_stats("cumtime").print_stats(48); print(s.getvalue()[:9000])
s=io.StringIO(); pstats.Stats(pr,stream=s).sort_stats("tottime").print_stats(16); print(s.getvalue()[:4000])
