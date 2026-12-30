from common import *
import common as c
from sklearn.linear_model import LinearRegression
import pandas as pd
results={}
for seed in range(8130,8160):
 n=20000; rng=np.random.default_rng(seed)
 j=rng.integers(4,size=n)
 x=np.choose(j,[-1.,1.,0.,0.]); b=np.choose(j,[0.,0.,-1.,1.])
 a=rng.binomial(1,.5,n); s=.001*x; z=s+1e-12*(x+.009*b)
 noise=rng.uniform(-np.sqrt(3),np.sqrt(3),n)*np.where(x==0,1.,.001)
 d=pd.DataFrame(dict(S=s,W=b,Z=z,A=a,Y=a*(s+.001*b*b)+noise))
 fit=make_pipeline(PolynomialFeatures(2,include_bias=False),LinearRegression())
 calls=[]; fn=ec.score_assessment
 ec.score_assessment=lambda *a,**k:calls.append((a,k))
 try: assess(d,outcome_learner=fit,q_bounds=(-2.,2.),cross_fit=True,n_folds=3)
 finally: ec.score_assessment=fn
 args,kw=calls[0]
 truth=-.5*((.001+1e-12-.001)**2+(9e-15)**2)
 ref=4*np.sqrt(.5*(1e-6+.009**2)/n)*1e-12
 origcol=ec._difference_columns
 for mode in (['today'] if BASE else ['trial','gap']):
  if mode=='gap': ec._difference_columns=lambda scores: np.column_stack([np.ones(n),scores[0],(z-s)*1e12])
  try: r=fn(*args,**kw)
  except ec.DataError as e:
   assert 'too close' in str(e); print('refused',seed)
   continue
  finally: ec._difference_columns=origcol
  e=last(r)
  if not e.supplies_inference:continue
  delta,eq=c.met if mode=='trial' and r.span['rank']==2 else (0.,0.)
  row=[support(r) and e.support.label=='supported',r.span['rank'],delta,eq,(e.psi-truth)/ref,e.std_error/ref,e.plugin_interval[0]<=truth<=e.plugin_interval[1]]
  results.setdefault(mode,[]).append(row)
  if len(results[mode])==1:print(seed,mode,row)
for mode,rows in results.items():
 v=np.array(rows)
 print(mode,len(rows),v.mean(0),'sd',v[:,4].std(ddof=1),'max delta,eq',v[:,2:4].max(0))
