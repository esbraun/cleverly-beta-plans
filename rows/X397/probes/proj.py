from common import *
from cleverly.msm import MSM
def design(arm,data):
 return np.column_stack([np.ones(len(data['x'])),np.broadcast_to(arm,len(data['x']))])
model=MSM(design=design,terms=('intercept','arm'),link='identity',design_kind='known')
def one(m,h,tiny=0,c=1,drop=False):
 i=np.arange(5*2*m); f=i//(2*m); A=i//c%2
 Y=5+A+np.random.default_rng(12).normal(size=len(i)//c)[i//c]
 z=pd.DataFrame(dict(y=Y,a=A,x=i,id=i//c,w=np.where(f<h,tiny,1.)))
 if drop: z=z[f>=h].reset_index(drop=True); f=f[f>=h]
 b=fit(z,None,cols={'id':'id'} if c>1 else {},f=f,msm=model,targeting_scheme='fold',outcome_learner=DummyRegressor())
 e=list(b.estimates.values())[1]
 print(m,h,tiny,c,drop,round(e.psi,7),round(e.variance,8),e.inference,e.ci,e.support.label)
 if not tiny and c==1:
  S=sum(np.var(Y[(f==j)&(A==a)],ddof=1) for j in range(h,5) for a in range(2)) if not drop else 0
  print('oracle',S/m/(5-h)**2*len(z)/(len(z)-1))
for m,c in [(30,1),(30,2),(4,1),(2,1),(1,1)]:
 for h in [1,3]:
  for t,drop in [(0,False),(0,True)]+([(1e-10,False),(1e-160,False),(1e-300,False)] if m==30 and h==1 else []):
   try: one(m,h,t,c,drop)
   except Exception as e: print(type(e).__name__,str(e)[:130])
for m,h in [(30,1),(4,3),(2,3)]:
 p=[]; v=[]
 for j in range(100):
  y=r.normal(size=(200,5-h,2,m))
  p.extend(np.diff(y.mean((1,3)),axis=1).ravel())
  v.extend(y.var(3,ddof=1).sum((1,2))/m/(5-h)**2*10*m/(10*m-1))
 print(m,h,2/(5-h)/m,np.var(p),np.mean(v))