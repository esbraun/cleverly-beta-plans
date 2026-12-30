from common import *
import pandas as pd
from cleverly import ReplicateDesign
from tests.unit.test_replicate_weights import _jk1
from sklearn.neighbors import KNeighborsRegressor
from sklearn.linear_model import LinearRegression
def draw(k,i):
 rng=np.random.default_rng(i); n=20000 if k==3 else 4000
 m=400 if k==1 else n; j=np.arange(n)%m
 g=rng.integers(4,size=m)[j]; x=np.choose(g,[-1.,1.,0.,0.]); b=np.choose(g,[0.,0.,-1.,1.])
 if k==1:b*=np.where((j%2==1)&(np.arange(n)//m%2==1),-1,1)
 if k==4:b*=rng.uniform(-1,1,n)
 a=rng.binomial(1,.5,m)[j]; s=.001*x
 d=[0,2e-6,4e-6,2e-5,.008][k]; beta=[0,0,0,.2,.5][k]
 y=a*(s+beta*b)+rng.normal(size=m)[j]*np.where(x==0,1.,.001)
 D=pd.DataFrame(dict(S=s,W=b*(10000 if k==4 else 1),A=a,Y=y,unit=j,wt=1.))
 kw=dict(cross_fit=True,n_folds=3,outcome_learner=make_pipeline(PolynomialFeatures(2),LinearRegression()),q_bounds=(-20.,20.))
 if k==1:kw['cluster']='unit'
 if k==2:
  D.loc[0,'wt']=30.
  cols=pd.DataFrame(_jk1(j%40)*D.wt.to_numpy()[:,None],columns=[f'r{z}' for z in range(40)])
  D=pd.concat([D,cols],axis=1);kw.update(weights='wt',replicates=ReplicateDesign(tuple(cols),'JK1'))
 if k==3:kw['outcome_learner']=LinearRegression()
 if k==4:kw.update(cross_fit=False,outcome_learner=KNeighborsRegressor(1));del kw['n_folds']
 for eps in (1e-12,1e-5):
  truth=2*eps*d*beta*(1/6 if k==4 else .5)-.5*((.001+eps-.001)**2+(eps*d)**2*(1/3 if k==4 else 1))
  try:
   r=assess(D.assign(Z=s+eps*(x+d*b)),**kw); e=last(r)
   label=e.support.label
   yield eps,(r.span['rank'],label,r.status,r.compared.status),e.plugin_interval[0]<=truth<=e.plugin_interval[1],(e.psi-truth)/e.plugin_std_error
  except Exception as ex:
   yield eps,str(ex)[:85],0,None
for k in ([4] if BASE else [4,1,2,3]):
 counts=Counter(); hits=Counter();z={}
 for i in range(9250,9290):
  for eps,status,hit,v in draw(k,i):
   key=eps,status;counts[key]+=1;hits[key]+=int(hit)
   if v is not None:z.setdefault(key,[]).append(v)
 for key,n in counts.items():print(k,key,n,hits[key],np.round(np.quantile(z.get(key,[0]),[0,.5,1]),3))
