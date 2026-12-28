"""IPSI, two visits, nobody who starts late stays uncensored; the risk there is .3+x and .3 elsewhere. Coverage today, and the decision of rev 6 and of the fix."""
from base import *
def tilt(p,o): return o*p/(o*p+1-p)
for od in (1.,2.):
 for x in (0.,.1,.2):
  c=[];n6=[];nn=[];zs=[]
  for s in range(100):
    n=1000; g=np.random.default_rng(s); w=np.arange(n)%2; a=(g.random(n)<.5).astype(int); p2=np.where(a==0,.3,.5); b=(g.random(n)<p2).astype(int); c2=np.where((a==0)&(b==1),0,(g.random(n)<.9).astype(int))
    d=pd.DataFrame(dict(W=w,A1=a,C1=1,A2=b,C2=c2,Y=np.where(c2==1,(g.random(n)<.3)*1.,np.nan)))
    r,f,e=run(d,DynamicRegimen("q",(Incremental(1.),Incremental(od))),censoring=["C1","C2"]); t=.3+x*.5*tilt(.3,od)
    k=(f.psi_scaled*(1-f.psi_scaled))**.5/e.plugin_std_error; pl=z.CAP["plans"]["q"]; nn.append(z.shift(z.cells_steps(z.CAP["data"],pl,f),z.CAP["data"].weights)*k); old.CAP.update(z.CAP); n6.append(old.by_steps(z.CAP["data"],pl,f).sum(1).mean()*k)
    c.append(e.ci[0]<=t<=e.ci[1]); zs.append((e.psi-t)/e.plugin_std_error)
  print("odds",od,"risk there +",x,"coverage",np.mean(c),"bias in SE",round(np.mean(zs),2),"shown by rev 6",np.mean(np.array(n6)<.5),"by the fix",np.mean(np.array(nn)<.5),e.inference,flush=True)
