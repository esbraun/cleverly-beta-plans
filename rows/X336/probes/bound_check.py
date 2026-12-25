"""The bound B of plan rev 4 against brute force: the largest change of a risk row when the bad cells' means move by up to R."""
import numpy as np
from itertools import product
lt=lambda t:np.logaddexp(0,-t); lr=lambda t:np.logaddexp(0,t)
rng=np.random.default_rng(0); worst={}
for scale in ("difference","log_ratio"):
  for case in range(400):
    k=rng.integers(2,6); P=rng.dirichlet(np.ones(k)); s=rng.normal(size=k)
    if scale=="difference": qt,qr=rng.normal(size=k),rng.normal(size=k); R=1.; clip=lambda q:q
    else: qt,qr=rng.uniform(.05,.95,k),rng.uniform(.05,.95,k); R=1.; clip=lambda q:np.clip(q,1e-9,1)
    if case%4==0:
        j=0
        s[0]=P@(qt-qr) if scale=="difference" else np.log((P@qt)/(P@qr))
    bad=rng.random((2,k))<.4
    if not bad.any(): continue
    if scale=="difference":
        row=lambda a,b:P@(s**2-2*s*(a-b))+(P@(a-b))**2; ate=P@(qt-qr); w=np.array([-2*(s-ate),2*(s-ate)])
        g=lambda m,q:-(m-q)**2; grad=(-2*ate,2*ate)
    else:
        def g(m,q): c=np.log(m/q); return m*lt(c)+q*lr(c)
        row=lambda a,b:P@(a*lt(s)+b*lr(s))-g(P@a,P@b); c=np.log((P@qt)/(P@qr)); w=np.array([lt(s)-lt(c),lr(s)-lr(c)]); grad=(lt(c),lr(c))
    # each bad cell's move range, clipped to the outcome's range
    lo=np.where(bad,np.array([clip(qt-R)-qt,clip(qr-R)-qr]),0); hi=np.where(bad,np.array([clip(qt+R)-qt,clip(qr+R)-qr]),0)
    size=np.maximum(-lo,hi); first=np.sum(P*np.abs(w)*size)
    m=np.array([P@qt,P@qr]); L,H=lo@P,hi@P
    D=max(g(*m)+grad[0]*x+grad[1]*y-g(m[0]+x,m[1]+y) for x,y in product((L[0],H[0]),(L[1],H[1])))
    B=first+D; base=row(qt,qr); top=0
    cells=np.argwhere(bad)
    for t in range(300):
        u=rng.random((2,k)) if t%2 else rng.integers(0,2,(2,k)); d=lo+(hi-lo)*u
        top=max(top,abs(row(qt+d[0],qr+d[1])-base))
    a=worst.setdefault(scale,[0,[],0]); a[0]=max(a[0],top/B); a[1].append(top/B)
    if case%4==0: a[2]=max(a[2],top/first if first>0 else np.inf)
for k,(m,r,f) in worst.items(): print(f"{k}: largest change over B: max {m:.4f}, median {np.median(r):.2f}; over the first-order part alone, score at the constant: max {f:.2f}")
