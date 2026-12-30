# Own code: truths by enumeration/dense grid and by simulating the intervened process.
import numpy as np, itertools, math
sig=lambda x:1/(1+np.exp(-x))
rng=np.random.default_rng(777)
from tests.studies import _msm_cumulative_bound_law as law
def yF(w,s,a,l,b): return sig(-.5+.7*w+.4*a+.5*b+.6*l+.3*s)
def yG(v,w,a,l,b): return sig(-.5+.5*w+.4*a+.5*b+.6*l+.3*v)
def yQ(w,a,l,b): return sig(-.5+.7*w+.4*a+.5*b+.6*l+.8*b*w+.8*(b-.5)*w*w)
def yH(w,a,l,b): return sig(-.5+.5*w+.4*a+.5*b+.6*l+.6*b*w)
# C6/C7/E2: exact sums; C5 exact
m={}
def lp(w,a): return sig(-.2+.6*w+.8*a)
b0=b1=0.
bl=[]
for w in(-1,0,1):
    bl.append(sum(.5*(lp(w,a) if l else 1-lp(w,a))*(yH(w,a,l,1)-yH(w,a,l,0)) for a in(0,1) for l in(0,1)))
bl=np.array(bl); print("H int",bl.mean()," W",(bl[2]-bl[0])/2, law.truth("E2"),law.truth("C7"))
mu={}
for a in(0,1):
  for b in(0,1):
    mu[a,b]=sum((.2 if s else .8)/3*(lp(w,a)*yF(w,s,a,1,b)+(1-lp(w,a))*yF(w,s,a,0,b)) for s in(0,1) for w in(-1,0,1))
xs=np.array([0,1,1,2.]);ys=np.array([mu[0,0],mu[1,0],mu[0,1],mu[1,1]]); print("C5",np.polyfit(xs,ys,1),law.truth("C5")); print("C4",mu[0,0],law.truth("C4"))
st=lambda s,a: sum((lp(w,a)*yF(w,s,a,1,a)+(1-lp(w,a))*yF(w,s,a,0,a))/3 for w in(-1,0,1))
print("C1",st(0,0),st(1,0),st(0,1)-st(0,0),st(1,1)-st(1,0),law.truth("C1"))
# normal laws: trapezoid grid
g=np.linspace(-9,9,3601); d=np.exp(-g*g/2); d/=d.sum()
f=sum(.5*np.where(l,lp(g,a),1-lp(g,a))*(yQ(g,a,l,1)-yQ(g,a,l,0)) for a in(0,1) for l in(0,1))
print("Q int,W",(d*f).sum(),(d*g*f).sum(),law.truth("C8"))
g2=np.linspace(-8,8,801); d2=np.exp(-g2*g2/2); d2/=d2.sum(); V,W=np.meshgrid(g2,g2,indexing="ij"); D=np.outer(d2,d2)
lev=lambda a: lp(W,a)*yG(V,W,a,1,a)+(1-lp(W,a))*yG(V,W,a,0,a)
t=lev(1)-lev(0); print("G",(D*t).sum(),(D*V*t).sum(),law.truth("C9"))
# O: four plans dummies + W slope
def lv(a,b): return lp(g,a)*sig(-.5+.7*g+.4*a+.5*b+.6)+(1-lp(g,a))*sig(-.5+.7*g+.4*a+.5*b)
c={k:(d*lv(*k)).sum() for k in mu}; sl=np.mean([(d*g*lv(*k)).sum() for k in mu]); print("O",c[0,0],c[1,0]-c[0,0],c[0,1]-c[0,0],c[1,1]-c[0,0],sl,law.truth("O"))
# Intervention simulation, 60 million units each, for C8, C9 and O
def flip(p): return rng.random(p.shape)<p
def sim(N,B,f):
    r=np.array([f(N) for _ in range(B)]); return r.mean(0),r.std(0,ddof=1)/np.sqrt(B)
def q(N):
    w=rng.standard_normal(N); a=(rng.random(N)<.5)*1.; l=flip(lp(w,a))*1.; u=rng.random(N)
    e=(u<yQ(w,a,l,1))*1.-(u<yQ(w,a,l,0)); X=np.column_stack([np.ones(N),w]); return np.linalg.lstsq(X,e,rcond=None)[0]
print("sim C8",sim(1_000_000,40,q))
def c9(N):
    v,w=rng.standard_normal((2,N)); u,u2=rng.random((2,N)); y=[]
    for a in(0,1): l=(u2<lp(w,a))*1.; y.append((u<yG(v,w,a,l,a))*1.)
    return np.linalg.lstsq(np.column_stack([np.ones(N),v]),y[1]-y[0],rcond=None)[0]
print("sim C9",sim(1_000_000,40,c9))
def o(N):
    w=rng.standard_normal(N); u,u2=rng.random((2,N)); ys=[]
    for a,b in((0,0),(1,0),(0,1),(1,1)):
        l=(u2<lp(w,a))*1.; ys.append((u<sig(-.5+.7*w+.4*a+.5*b+.6*l))*1.)
    X=np.column_stack([np.repeat(np.eye(4),N,0)]) if 0 else None
    mw=w.mean(); s=np.mean([((w-mw)*(y-y.mean())).sum() for y in ys])/((w-mw)**2).sum()
    k=[y.mean() -s*mw for y in ys]; return np.array([k[0],k[1]-k[0],k[2]-k[0],k[3]-k[0],s])
print("sim O",sim(1_000_000,30,o))
# Mix
print("Mix",.012*2)
