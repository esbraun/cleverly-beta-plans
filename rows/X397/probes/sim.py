from common import *
exec(open(__file__.replace('sim.py', 'proj.py')).read().split('def one')[0])
for m,h,R in [(1,3,160),(1,1,100),(2,3,60),(30,1,60)]:
 i=np.arange(10*m); f=i//(2*m); A=i%2; N=2*m*(5-h)
 vals=[];stat={}
 for j in range(R if sys.argv[1]=='trial' else 2):
  y=np.random.default_rng(j+12).uniform(-np.sqrt(3),np.sqrt(3),size=len(i))
  z=pd.DataFrame(dict(y=5+A+y,a=A,x=i,w=(f>=h)*1.))
  b=fit(z,None,f=f,msm=model,targeting_scheme='fold',outcome_learner=DummyRegressor())
  e=list(b.estimates.values())[1]
  stat[e.inference]=stat.get(e.inference,0)+1
  yy=y.reshape(5,m,2)[h:]
  D=np.diff(yy.mean(1)).ravel()
  S=yy.var(1,ddof=1).sum()/m/(5-h)**2 if m>1 else 0
  calc=(S+D.var()/(N-1))*len(i)/(len(i)-1)
  if not j: print(m,h,e.psi,e.variance,calc,e.inference,e.supplies_inference)
  if not e.supplies_inference: continue
  lo,hi=e.ci
  vals.append([e.psi,e.variance,lo<=1<=hi,abs(calc-e.variance),D.var(ddof=1)/len(D)])
 if vals:
  print(m,h,stat,np.var(np.array(vals)[:,0]),np.mean(vals,0),np.max(vals,0)[3])
 else: print(stat)
