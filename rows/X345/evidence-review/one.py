from collections import Counter
import warnings,numpy as np,pandas as pd
from cleverly.interventions import Stochastic
from cleverly.longitudinal import SDR,DynamicRegimen
from sklearn.linear_model import LinearRegression,LogisticRegression
warnings.filterwarnings("ignore")
g=np.random.default_rng(345)
N,m=400,10
n=N+m
def mix(q,label):
 return DynamicRegimen(label,(Stochastic(lambda h:np.tile([1-q,q],(n,1)),label,density_kind="known"),))
z=g.binomial(m,.15,6500)
u=z[(z==0)|(z==m)]
f=pd.DataFrame(dict(A=(np.arange(n)>=N).astype(int),W=(np.arange(n)%10==0).astype(int)))
out=[]
for (a,b,c),freq in Counter(zip(g.binomial(40,.2,len(u)),g.binomial(360,.2,len(u)),u)).items():
 y=np.zeros(n)
 for j,k in enumerate((b,a)):y[np.flatnonzero(f.W==j)[:k]]=1
 y[N:]=c/m
 f["Y"]=y
 r=SDR({"hi":mix(.04,"hi"),"lo":mix(.02,"lo")},reference="lo",outcome_learner=LinearRegression(),treatment_learner=LogisticRegression(),random_state=0,n_folds=1).fit(f,outcome="Y",treatment=["A"],baseline=["W"],time_varying=[[]])
 h,l=[f"ey_regimen[{s}]" for s in ["hi","lo"]]
 d=r.contrast(lambda x:x[0]-x[1],[h,l],gradient=lambda x:np.array([1.,-1.]))
 def parts(lab):
  s=next(iter(r.fits[lab].steps))
  return s.clever[N:],min(3/m,np.mean((s.targeted[:N]-y[:N])**2))
 x,v=parts("hi")
 t,w=parts("lo")
 def share(x,v,e):
  b=sum(x*x)*v/n**2
  return b/(b+e.variance)
 lo,hi=d.plugin_interval
 print(d.psi,d.plugin_std_error,lo,hi,d.scale,d.components is None,d.rule_widened);break;out.extend([(d.supplies_inference,max(share(x,v,r[h]),share(t,w,r[l])),share(x-t,max(v,w),d),lo<=-.001<=hi)]*freq)
shown,s1,s2,cover=np.array(out).T
print(len(u),sum(shown),max(s1),min(s2),cover.mean(),cover.std()/np.sqrt(len(u)))
