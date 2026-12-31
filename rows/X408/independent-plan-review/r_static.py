"""Hazard engine, static treated arm, full samples only: does today's interval for the total cover in other laws?
args: none. Seeds 408995. Laws vary first hazard, W effect, and the last survival (m expected survivors among those at risk)."""
from routes import *
print("n h1 m wdep: full fits, covers, median SE, 1-truth, median reach below 1, unconverged")
for n in (100,600,2000):
  for h1 in (.2,.8,.95):
    for m in (1,3):
     for wdep in (0,1):
      risk=n/2*(1-h1); s=m/risk
      if s>.7: continue
      R=60 if n<2000 else 30; out=[]
      for i in range(R):
        g=np.random.default_rng([408995,n,int(h1*100),m,wdep,i]); w=np.repeat([0,1],n//2)
        # survival differs by W when wdep: 0 for W=0, 2s for W=1
        sv=np.where(w==1,2*s,0) if wdep else np.full(n,s)
        while True:
            a=g.integers(0,2,n); e1=g.random(n)<np.where(a==1,h1,.1); e2=e1|(g.random(n)<np.where(a==1,1-sv,.2))
            if (a==1).any() and e2[a==1].all() and (~e1[a==1]).any(): break
        P=g.random(n)<.5
        z=pd.DataFrame(dict(W=w,A=a,P1=P&e1,P2=P&e2,Q1=~P&e1,Q2=~P&e2)).astype(int)
        try: r=seeded(z,"hazard",regimens=one)
        except Exception as x: print("err",type(x).__name__,str(x)[:80]); continue
        with proto.setting("off"): e=total(r)
        if not e.supplies_inference: continue
        t=1-(1-h1)*s; out.append((e.ci[0]<=t<=e.ci[1],e.plugin_std_error,e.psi-e.ci[0],not r.converged))
      o=np.array(out,float)
      print(n,h1,m,wdep,":",len(o),int(o[:,0].sum()),"%.2e"%np.median(o[:,1]),"%.4f"%(1-t),"%.4f"%np.median(o[:,2]),int(o[:,3].sum()),flush=True)
