import warnings,numpy as np,pandas as pd
from collections import Counter
from cleverly.longitudinal import SDR,LTMLE,DynamicRegimen
from sklearn.linear_model import LinearRegression,LogisticRegression
warnings.filterwarnings("ignore")
rng=np.random.default_rng(345)
for N,H in [(18000,6),(2400,6)]:
 m=4
 L=np.repeat([0,1],[N+N//H,m*(H+1)])
 a=(np.arange(len(L))%(H+1)==H).astype(int)
 w=((np.arange(len(L))//(H+1))%100==1).astype(int)
 f=pd.DataFrame(dict(W=np.tile(w,2),L2=np.tile(L,2),B=np.repeat([1,0],len(L)),A=np.tile(a,2)))
 f["C1"]=f["C2"]=1
 f.loc[len(f)-1,"C2"]=0
 rule=DynamicRegimen("mix",(1,lambda h:h["L2"]),rule_kind="known")
 cells=[np.flatnonzero((L+a==0)&(w==j)) for j in (0,1)]
 truth=(42+m*H*.5)/(N+m*H)
 z=rng.binomial(m,.5,12000)
 flat=z[(z==0)|(z==m)]
 counts=Counter(zip(flat,*[rng.binomial(len(c),42/N,len(flat)) for c in cells]))
 for cls in [SDR,LTMLE]:
  rows=[]
  for (u,x,b),freq in counts.items():
   y=np.zeros(len(f))
   y[cells[0][:x]]=y[cells[1][:b]]=1
   hot=np.flatnonzero(L*a)
   y[hot]=u/m
   y[-1]=np.nan
   f["Y"]=y
   r=cls({"mix":rule},outcome_learner=LinearRegression(),treatment_learner=LogisticRegression(),censoring_learner=LogisticRegression(),n_folds=1,random_state=0).fit(f,outcome="Y",treatment=["B","A"],censoring=["C1","C2"],baseline=["W"],time_varying=[[],["L2"]])
   e=next(iter(r.estimates.values()))
   t=next(s for s in next(iter(r.fits.values())).steps if s.time==2)
   v=np.mean((y[np.r_[*cells]]-t.targeted[np.r_[*cells]])**2)
   d=sum(t.clever[hot]**2)/len(f)**2
   share=lambda p:p*d/(p*d+e.variance)
   lo,hi=e.plugin_interval
   rows.extend([(e.supplies_inference,e.support.label=="supported",share(v),lo<=truth<=hi,share(.25))]*freq)
  shown,supported,s,hit,fix=np.array(rows).T
  print(N,cls.__name__,len(flat),len(counts),round(np.median(s),5),flush=True)
  for group in [shown>0,(shown>0)&(s<=.1),(shown*supported>0)&(s<=.01),(shown>0)&(fix<=.1)]:
   n=group.sum()
   p=hit[group].mean()
   print(n,round(p,4),round(np.sqrt(p*(1-p)/n),4),flush=True)
