from common import *
import common as c
from sklearn.linear_model import LinearRegression
import pandas as pd
def one(i,eps=1e-12,n=int(sys.argv[2])):
 rng=np.random.default_rng(i)
 j=rng.integers(4,size=n)
 w=np.choose(j,[-1.,1.,0.,0.]); b=np.choose(j,[0.,0.,-1.,1.])
 a=rng.binomial(1,.5,n); s=.001*w; z=s+eps*(w+.009*b)
 tau=s+(.01*b if "wrong" in sys.argv else 0.)
 y=a*tau+.0005*b*b+rng.uniform(-np.sqrt(3),np.sqrt(3),n)*np.where(w==0,1.,.001)
 d=pd.DataFrame(dict(S=s,W=b,Z=z,A=a,Y=y))
 from sklearn.preprocessing import FunctionTransformer
 def terms(X):
  b,s,a=np.asarray(X).T
  return np.column_stack([b,s,a,b*a,s*a])
 fit=make_pipeline(FunctionTransformer(terms),LinearRegression())
 if 'wrong' in sys.argv: fit=LinearRegression()
 if 'gap' in sys.argv:
  ec._difference_columns=lambda scores: np.column_stack((np.ones(n),scores[0],(z-s)/eps))
 r=assess(d,outcome_learner=fit,q_bounds=(-2.,2.),cross_fit=True,n_folds=3)
 e=last(r)
 h=(z-s)/eps
 oracle=4*np.sqrt((h*h*np.where(w==0,1.,1e-6)).mean()/n)
 gap=(.001+eps)-.001
 truth=(-.5*(gap**2+(.009*eps)**2)+(.01*.009*eps if 'wrong' in sys.argv else 0.))/eps
 if BASE: delta=eq=left=np.nan
 else:
  p=c.target.pooled; B=p.numerators_t
  u=p.weight_t*(y-p.q_t)-p.weight_r*(y-p.q_r)
  left=np.linalg.norm(u*(h-B@np.linalg.lstsq(B,h,rcond=None)[0]))/np.linalg.norm(u*h)
  delta,eq=c.met if r.span['rank']==2 else (0.,0.)
 return [support(r) and e.support.label=='supported',r.span['rank'],delta,eq,left,(e.psi/eps-truth)/oracle,e.plugin_std_error/eps/oracle,e.plugin_interval[0]<=truth*eps<=e.plugin_interval[1], e.supplies_inference and abs(e.psi/eps-truth)<=1.96*e.std_error/eps]
if 'fix' in sys.argv:
 def fixed(p,d,w,t,r):
  B=p.numerators_t
  u=w*(p.weight_t*(p.y-p.q_t)-p.weight_r*(p.y-p.q_r))
  left=t-B@np.linalg.lstsq(B,t,rcond=None)[0]
  return observe(p,d,w,t,r) and np.linalg.norm(u*left)<=.01*np.linalg.norm(u*t)
 ec._pair_holds=fixed
for eps in [1e-12]:
 rows=[]; errors=Counter()
 for i in range(8130,8130+int(sys.argv[1])):
  try: rows.append(one(i,eps))
  except Exception as x:
   if not errors: print(type(x),str(x)[:200])
   errors[str(x)[:35]]+=1
   continue
  if len(rows)==1: print(i,eps,rows[0])
 if rows:
  a=np.array(rows); print(eps,len(rows),'mean',a.mean(0),'sd',a[:,5].std(ddof=1),'minmax',a[:,2:5].min(0),a[:,2:5].max(0),'supported misses',sum(a[:,0]*(1-a[:,-1])))
 print(errors)
