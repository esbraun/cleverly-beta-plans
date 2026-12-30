"""Floating-point partition on: the 1e8 weight law, tiny, and the link witnesses of T9e."""
from h import *
import h as H
from types import SimpleNamespace as NS
out=[0,0,0]
for s in range(10):
    g=np.random.default_rng(38500+s); a,v=g.integers(2,size=(2,400)); w=g.random(400)
    y=np.where((v==1)&(a==1)&(w>.5),0.,g.gamma(2,2.5,400))
    r=fit(pd.DataFrame(dict(A=a,V=v,W=w,Y=y)),lambda l,t,h:np.c_[np.ones(400),.7*np.asarray(h["V"])],("low","slope"),
          weights=lambda l,t,h:np.where(np.asarray(h["V"])==1,1e8,1.),weights_kind="known")
    P=fparts(C["d"],C["m"]); out[0]+=flagged(P,0,y,a); out[1]+=flagged(P,1,y,a)
print("weight 1e8: low flagged",out[0],"slope flagged",out[1],"of 10")
X=np.c_[np.ones(3),[-1.,0.,1.]][:,None,:]
for link in ("identity","log","logit"):
    m=NS(model=NS(design=X,weights=np.ones((3,1)),link=link),projection=NS(beta=np.array([.75,.5])))
    print(link,"slope reads",fparts(NS(weights=np.ones(3)),m)[2][:,0,1].tolist())
x=np.tile([-1.,0.,1.],2); v=np.repeat([0.,1.],3)
for c in (0.,.3):
    m=NS(model=NS(design=np.c_[np.ones(6),v-c,x,x*(v-c)][:,None,:],weights=np.ones((6,1)),link="identity"),projection=NS(beta=np.zeros(4)))
    P=fparts(NS(weights=np.ones(6)),m); print("two slopes, centre",c,"blocks",len(P[1]),"reads",P[2][:,0,3].tolist())
# the hazard fixtures and others of repeat.py use the same helper; random splits against known direct sums, random coding
rng=np.random.default_rng(938600); ok=0
for k in range(300):
    G=int(rng.integers(2,5)); q=rng.integers(1,4,G); n=300; gi=rng.integers(G,size=n); p=int(q.sum())
    Z=rng.normal(size=n)*10**rng.uniform(-3,3); D=np.zeros((n,p)); o=0
    for b in range(G):
        for e in range(q[b]): D[:,o]=(gi==b)*(Z/np.abs(Z).max())**e; o+=1
    T=rng.normal(size=(p,p)); D=(D@T)*10**rng.uniform(-4,4,p)
    m=NS(model=NS(design=D[:,None,:],weights=10**rng.uniform(-4,4,(n,1)),link="identity"),projection=NS(beta=np.zeros(p)))
    lab=fparts(NS(weights=np.ones(n)),m)[0][:,0]
    ok+=len(set(zip(lab,gi)))==G and len(set(lab))==G
print("known groups recovered under random recoding",ok,"of 300")
