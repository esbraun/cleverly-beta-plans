import numpy as np
from scipy.special import expit
rng=np.random.default_rng(2); q=1.959964
def run(n,g,p1,p0,odds,R=200000):
    N1=rng.binomial(n,g,R).astype(float); b=rng.binomial(N1.astype(int),p1).astype(float); u=rng.binomial((n-N1).astype(int),p0).astype(float)
    ok=(b>=5)&(b+u>0); N1,b,u=N1[ok],b[ok],u[ok]
    m=odds*g/(odds*g+1-g); tr=(m-g)*(p1-p0)
    q1=b/N1;q0=u/(n-N1);e0=(b+u)/n;e1=m*q1+(1-m)*q0;d=e1-e0
    w1=m/g;w0=(1-m)/(1-g)
    cells=[(b,1-e0,w1*(1-q1)),(N1-b,-e0,-w1*q1),(u,1-e0,w0*(1-q0)),(n-N1-u,-e0,-w0*q0)]
    V=lambda f:(sum(c*f(x,y)**2 for c,x,y in cells)/n-(sum(c*f(x,y) for c,x,y in cells)/n)**2)/n
    v0,v1,vd=V(lambda x,y:x),V(lambda x,y:y),V(lambda x,y:y-x)
    r=(v1+v0-vd)/2/np.sqrt(v1*v0)
    def lim(p,v):
        c=np.log(p/(1-p));h=q*np.sqrt(v)/(p*(1-p));return p-expit(c-h),expit(c+h)-p
    d1,u1=lim(e1,v1);d0,u0=lim(e0,v0)
    l=d-np.sqrt(np.maximum(d1**2+u0**2-2*r*d1*u0,0));h=d+np.sqrt(np.maximum(u1**2+d0**2-2*r*u1*d0,0))
    s=q*np.sqrt(vd)
    return dict(n=n,g=g,p1=p1,p0=p0,odds=odds,events=n*(g*p1+(1-g)*p0),mover=1-np.mean((l>tr)|(h<tr)),low=np.mean(l>tr),wald=1-np.mean((d-s>tr)|(d+s<tr)),ratio=np.mean(h-l)/np.mean(2*s))
out=[]
for n in (1000,4000,20000):
  for ev in (20,50,100,200):
    for g in (.2,.5,.8):
      for rr in (1,3,10,30,1000):
        for odds in (1.1,1.25,1.5,2,3,5):
          p1=ev/n/(g+(1-g)/rr)
          if p1<.6: out.append(run(n,g,p1,p1/rr,odds,20000))
out.sort(key=lambda x:x['mover'])
import collections
print(len(out),"MOVER<.93:",sum(o['mover']<.93 for o in out),"WALD<.93:",sum(o['wald']<.93 for o in out),"MOVER<.93 & WALD>.94:",sum(o['mover']<.93 and o['wald']>.94 for o in out))
for o in out[:18]+[o for o in out if o['p1']/o['p0']<=11 and o['events']>=99][:12]: print({k:round(float(v),4) for k,v in o.items()})
