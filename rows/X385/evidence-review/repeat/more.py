from cleverly.longitudinal import SDR,IPSI
from cleverly.interventions import Incremental
for cls in ["SDR","IPSI"]:
 print(cls,flush=True)
 code=open('scratch/msm.py').read().replace("LTMLE({",cls+"({").replace("range(120)","range(30)")
 if cls=="IPSI":
  code=code.replace('"r":d','"r":Incremental(2.)').replace("on=(a==1)&(w>.5)","on=a==1").replace('7.5','(25/3)')
 try:exec(code)
 except Exception as e:print(type(e).__name__,str(e)[:185])
from cleverly.inference.node_variance import hazard_bound
for n in (1,4,5,6):
 b=hazard_bound(n,.05);print(n,b,b*(1-b),min(.5,b)*(1-min(.5,b)))
from cleverly.longitudinal import SequentialGComputation
from cleverly.learners import GLM
from cleverly.longitudinal.sequential import constant_nodes
g=np.random.default_rng(393);n=400
a=g.integers(2,size=n);w=g.random(n);y=g.binomial(1,.2,n)
f=pd.DataFrame(dict(A=a,W=w,Y=y,Z=np.where(y,np.nan,0.)))
r=SequentialGComputation({"r":d},outcome_learner=GLM(),pseudo_learner=GLM(family="gaussian"),random_state=0).fit(
 f,outcome=["Y","Z"],treatment="A",baseline=["W"],time_varying=[[],[]])
print([(constant_nodes(x),int((x.steps[-1].clever!=0).sum())) for x in r.fits.values()],[e.inference for e in r.estimates.values()])

