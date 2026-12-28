"""LTMLE and SDR recomputed in plain numpy on a two-visit law, against the library."""
import sys,warnings; warnings.filterwarnings("ignore"); sys.path.insert(0,"/home/user/x362")
import numpy as np, pandas as pd
from scipy.optimize import brentq
from cleverly.longitudinal import LTMLE,SDR,DynamicRegimen
from cleverly.interventions import *
from cleverly.interventions import FittedPolicy,ModifiedPolicy,Randomizer
from tests.discrete_law_longitudinal import CellMeans
import cleverly; print(cleverly.__file__)
r=np.random.default_rng(3); n=6000
W=r.integers(0,2,n); A1=(r.uniform(size=n)<.3+.4*W).astype(int); L=(r.uniform(size=n)<.2+.4*A1+.2*W).astype(int)
G2=np.array([[.5,.3,.2],[.2,.3,.5]])[L]; A2=(r.uniform(size=n)[:,None]>G2.cumsum(1)).sum(1)
Y=.5*W+A1*.4+A2*(1+.5*L)+r.normal(size=n)*.3
wt=r.uniform(.5,1.5,n)
d=pd.DataFrame(dict(W=W,A1=A1,L=L,A2=A2,Y=Y,wt=wt)); G1=np.column_stack([.7-.4*W,.3+.4*W])
# policies as branch lists (prob, map: level a, row -> level)
M=lambda f:np.array([f(a) for a in range(3)])
P=[[(1.,M(lambda a:a))],[(.25,M(lambda a:0)),(.75,M(lambda a:min(a+1,2)))],[(1.,M(lambda a:0))],[(.5,M(lambda a:a)),(.2,M(lambda a:2)),(.3,M(lambda a:1))]]
def pol(b):
    maps=np.array([m for _,m in b])
    return ModifiedPolicy("p",apply=(lambda a,h,e:maps[np.asarray(e,int),np.asarray(a,int)].astype(float)),randomizer=Randomizer(tuple(range(len(b))),tuple(p for p,_ in b)),policy_kind="known") if len(b)>1 else ModifiedPolicy("p",apply=lambda a,h:maps[0][np.asarray(a,int)].astype(float),policy_kind="known")
lo,hi=-3.,6.; y=(Y-lo)/(hi-lo); ex=lambda x:1/(1+np.exp(-x)); lg=lambda p:np.log(p/(1-p))
def cell(keys,t,w,tr):
    k=np.zeros(n,int)
    for c in keys: k=k*3+c
    s=np.bincount(k[tr],w[tr]*t[tr],minlength=300); m=np.bincount(k[tr],w[tr],minlength=300)
    return lambda *c: (lambda q:np.divide(s,m,out=np.zeros(300),where=m>0)[q])(sum(np.asarray(x)*3**(len(c)-1-i) for i,x in enumerate(c)))
def fluct(y_,Q,h,w): 
    f=lambda e:np.sum(w*h*(y_-ex(lg(Q)+e))); return brentq(f,-5,5,xtol=1e-14)
keep=ModifiedPolicy("k",apply=lambda a,h:np.asarray(a),policy_kind="known")
flip=ModifiedPolicy("z",apply=lambda a,h:np.ones(len(a)),policy_kind="known") # visit 1: everybody to 1
for E in (LTMLE,SDR):
  for weights in (False,True):
    it=iter([pol(b) for b in P])
    res=E([DynamicRegimen("q",(flip,FittedPolicy("f",fit=lambda fr:next(it),target="fold_average")))],outcome_learner=CellMeans(),pseudo_learner=CellMeans(),n_folds=4,q_bounds=(lo,hi),g_bounds=(1e-6,1.),random_state=1,simultaneous=False).fit(d,outcome="Y",treatment=["A1","A2"],baseline=["W"],time_varying=[[],["L"]],treatment_probabilities={"A1":{a:G1[:,a] for a in range(2)},"A2":{a:G2[:,a] for a in range(3)}},**({"weights":"wt","mechanism_law":"target"} if weights else {}))
    own=np.asarray(res.folds.assignment); f=next(iter(res.fits.values())); w=wt*(n/wt.sum()) if weights else np.ones(n); psis=[]; ic=np.zeros(n)
    for k,b in enumerate(P):
        tr=own!=k; te=~tr
        q2=cell((W,A1,L,A2),y,w,tr); Q2=np.column_stack([q2(W,A1,L,np.full(n,a)) for a in range(3)])
        num=np.zeros(n)
        for p,m in b: num+=p*sum(G2[:,a]*(m[a]==A2) for a in range(3))
        r2=num/G2[np.arange(n),A2]; r1=(A1==1)/G1[:,1]
        carry=lambda Q:sum(p*Q[np.arange(n),m[A2]] for p,m in b)
        obs=Q2[np.arange(n),A2]
        if E is LTMLE:
            v2=carry(Q2); q1=cell((W,A1),v2,w,tr); Q1=q1(W,np.ones(n,int)); 
            e2=fluct(y[te],obs[te],(r1*r2)[te],w[te]); T2=ex(lg(Q2)+e2); V2=carry(T2)
            e1=fluct(V2[te],Q1[te],r1[te],w[te]); V1=ex(lg(Q1)+e1)
            D=V1+r1*(V2-V1)+r1*r2*(y-T2[np.arange(n),A2])
            psi=np.average(V1[te],weights=w[te])
        else:
            ph2=carry(Q2)+r2*(y-obs); q1=cell((W,A1),ph2,w,tr); Q1=q1(W,np.ones(n,int)); D=Q1+r1*(ph2-Q1); psi=np.average(D[te],weights=w[te])
        psis.append(psi); ic[te]=(n*w*(D-psi)/(4*w[te].sum()))[te]
    hand=lo+(hi-lo)*np.mean(psis); se=(hi-lo)*np.sqrt(np.sum(ic**2))/n; e=next(iter(res.estimates.values()))
    print(E.__name__,"weights" if weights else "", "lib %.10f hand %.10f | se lib %.10f hand %.10f (ddof n/(n-1) %.10f) | folds"%(e.psi,hand,e.plugin_std_error,se,se*np.sqrt(n/(n-1))),np.abs(np.array(psis)-f.fold_estimates).max())
    print("   truth-ish: fold policies differ:",np.round(lo+(hi-lo)*np.array(psis),4))
