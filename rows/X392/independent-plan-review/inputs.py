"""Reviewer's inputs: unit change, one-value outcome, few clusters, near-floor pencils, contrast of two affected."""
from laws import *
def show(t,o):print(t,{m:(v if isinstance(v,str) else [tuple(np.round(x[:2],5)) for x in v[:2]]+[None if v[2] is None else tuple(np.round(v[2][1:],3))]) for m,v in o.items()},flush=True)
W=("base","blend","truth")
d,q=LAWS["ordinary"](np.random.default_rng(1),200);T=q.sum(1)
show("plain",modes(d,T,True,W))
for u in(1e-3,1e4):show(f"S x{u}",modes(d.assign(S=d.S*u),T,True,W))
show("S+100",modes(d.assign(S=d.S+100),T,True,W))
for u in(1e-3,1e3):
    c,qc=LAWS["cont"](np.random.default_rng(1),200);S1=dict(q_bounds=(0,u))
    show(f"cont Y x{u}",modes(c.assign(Y=c.Y*u),qc.sum(1)*u,True,W,learner=LinearRegression(),opts=S1))
show("arm all one",modes(d.assign(Y=np.where(d.A==1,1,d.Y)),T,True,W))
show("all one",modes(d.assign(Y=1),T,True,W))
show("6 clusters",modes(d.assign(C=np.arange(200)*6//200),T,True,W))
show("weights 80% zero",modes(d.assign(w=np.where(np.arange(200)%5,0.,1.)),T,True,W))
show("one heavy weight",modes(d.assign(w=np.where(np.arange(200)==7,300.,1.)),T,True,W))
show("one heavy weight A",modes(d.assign(w=np.where(np.arange(200)==7,300.,1.)),T,False,W))
