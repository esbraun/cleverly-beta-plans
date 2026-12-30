import pandas as pd
from sweep import *
def fit(d,scale,x=0):
 run=hold(d,scale,weights="wt")
 s=.15+.25*d.W.to_numpy();z=s+4.3e-6
 if x:s[d.wt==0]=x;z[d.wt==0]=-x
 a=run(s,z)
 return a.span["rank"],np.array([(e.psi,e.plugin_std_error) for _,_,e in a.rows()])
for scale in ("difference","log_ratio"):
 for seed in range(3):
  d=frame(pattern(780,0.,1.),seed=seed)
  d.loc[500:,"wt"]=0
  rank,r=fit(d,scale)
  for op,t,x in [("changed",d,1e200),("front",pd.concat([d[500:],d[:500]]),0),("mixed",d.sample(frac=1,random_state=381),0),("drop",d[:500],0)]:
   try:
    k,v=fit(t.reset_index(drop=True),scale,x)
    print(scale,seed,op,rank,k,(v!=r).sum(),"move in SE", "%.3g"%np.max(abs(v-r)/r[:,1:]))
   except Exception as exc: print(scale,seed,op,type(exc).__name__,str(exc)[:60])

