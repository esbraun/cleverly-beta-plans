import sys,numpy as np
sys.path.insert(0,"plans/rows/X381/probes/third")
import coverage3 as c
from scipy.special import expit,ndtr
r=c.r
x=np.array([.1,1.,3.])
s=np.r_[-x,x]
e=expit(2*s)
h=np.cross(x*(expit(2*x)-.5),np.ones(3))
h/=h.max()
q=np.c_[1-e,e]*.5
w=np.c_[1-e,e]*(.5+.42*np.tile(h,2))[:,None]
r.G=np.full(6,.5)
r.WRONG_Q=w
c.S=s
c.phi=np.c_[np.ones(6),s]
p=np.stack([1-q,q],2)/12
def J(m):return np.mean(s*s*e*(1-e)*m.sum(1))
print(h,J(q),J(w),J(q)/J(w),2*ndtr(1.96*J(q)/J(w))-1)
rng=np.random.default_rng(381)
for n in (6000,24000):
 out=[]
 for b in rng.multinomial(n,p.ravel(),size=500).reshape(-1,6,2,2)/n:
  y=b[:,:,1]/b.sum(2)
  r.WRONG_Q=w
  a=c.fit(b,n,[1e-12,1.],"wrong","known")
  r.WRONG_Q=np.clip(y,1e-7,1-1e-7)
  out.append(a+c.fit(b,n,[1e-12,1.],"wrong","known"))
 z=np.array(out)
 d=z[:,:,0]-2
 print(n,np.round(d.mean(0),4),np.round((abs(d)<=1.96*z[:,:,1]).mean(0),3),np.round(np.sqrt(np.mean((d[:,::2]-d[:,1::2])**2,0))/d[:,1::2].std(0),4),flush=True)
