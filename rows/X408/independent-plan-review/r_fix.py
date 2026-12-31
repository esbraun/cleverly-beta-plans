"""Repair A: which full totals come back, and do they cover? Seed 408998. A static or dynamic plan, 2 visits, n 100/600."""
import sys,fix
from routes import *
W=lambda x:float(x[0]+.9*x[1])
for eng in (sys.argv[1],):
  for plan in sys.argv[2:3]:
    for n in (int(sys.argv[3]),):
      R=int(sys.argv[4]); k=np.zeros(6,int)
      for i in range(R):
        g=np.random.default_rng([408998,n,i]); m=3; s=m/(n/4)
        while True:
            a=g.integers(0,2,n); w=np.repeat([0,1],n//2); f=(a==1) if plan=="static" else a==w
            e1=g.random(n)<np.where(f,.5,.1); e2=e1|(g.random(n)<np.where(f,1-s,.2))
            if e2[f].all() and (~e1[f]).any(): break
        P=g.random(n)<.5; z=pd.DataFrame(dict(W=w,A=a,P1=P&e1,P2=P&e2,Q1=~P&e1,Q2=~P&e2)).astype(int)
        r=seeded(z,eng,regimens=one if plan=="static" else REG); N=[f"cif_regimen[rule, {c} @ t=2]" for c in "PQ"]
        e=total(r); u=r.contrast(W,N); t=1-.5*s; lo=lambda x:abs
        def off(fn):
            with proto.setting("off"): return fn()
        E0=off(lambda:total(r)); U0=off(lambda:r.contrast(W,N)); V=off(lambda:u)
        k+=[e.supplies_inference,E0.ci[0]<=t<=E0.ci[1],u.supplies_inference,U0.ci[0]<=.95*t<=U0.ci[1],r.rmst("rule",3).supplies_inference,1]
      print(eng,plan,n,"T kept %d, covers today %d | P+.9Q kept %d, covers today %d | RMST kept %d | of %d"%tuple(k),flush=True)
