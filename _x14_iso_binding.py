import numpy as np
from scipy.stats import norm
from tests import discrete_law_survival as m
def probs_for(h):
    h2 = m.H2.copy(); h2[:, 1, :, 1] = h
    p = np.array([m._mass_of(pt, None, h2) for pt in m.SUPPORT]); return p/p.sum()
def eif(p, name):
    out=[]
    for i in range(len(p)):
        base=p.astype(complex); d=np.zeros_like(base); d[i]=1
        s=1e-30; out.append(np.imag(m.functional((1-1j*s)*base+1j*s*d,name))/s)
    return np.array(out)
t1="risk_regimen[always @ t=1]"; t2="risk_regimen[always @ t=2]"
for n in (2000, 500):
  for h in (0.02,0.05,0.08,0.1,0.15,0.25):
    p=probs_for(h); r1=float(m.functional(p,t1)); r2=float(m.functional(p,t2))
    e1,e2=eif(p,t1),eif(p,t2); sd2=np.sqrt(np.sum(p*e2**2)); sdd=np.sqrt(np.sum(p*(e2-e1)**2))
    # expected node-2 events in always followers
    ev=sum(pi for pt,pi in zip(m.SUPPORT,p) if pt[1]==1 and pt[3]==0 and pt[5]==1 and pt[6]==1 and pt[7]==1)*n
    cells=[sum(pi for pt,pi in zip(m.SUPPORT,p) if pt[0]==w and pt[1]==1 and pt[3]==0 and pt[4]==l and pt[5]==1 and pt[6]==1 and pt[7]==1)*n for w in (0,1) for l in (0,1)]
    print(n,h,round(r1,4),round(r2,4),"sd2",round(sd2,3),"sdd",round(sdd,3),"bind",round(norm.cdf(-(r2-r1)*np.sqrt(n)/sdd),3),"events",round(ev,1),"min cell",round(min(cells),1))
