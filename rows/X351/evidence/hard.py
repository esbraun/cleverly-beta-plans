"""Hard inputs for the walk's metric: solver level, against Newton."""
import warnings,sys,numpy as np
warnings.simplefilter("ignore")
from multiprocessing import Pool
from scipy.special import expit
import prototype
from cleverly.fluctuation import InitialFit,solve_fluctuation
from cleverly.fluctuation.submodel import Submodel
def make(kind,seed):
    r=np.random.default_rng(seed);n=500
    v=r.normal(size=n); v2=r.binomial(1,.02 if kind=="onerow" else .2,n).astype(float)
    if kind=="onerow": v2[:]=0; v2[r.integers(n)]=1
    w=r.normal(size=n); g=expit((1.8 if kind=="overlap" else .3)*w).clip(.01,.99); a=r.binomial(1,g)
    p=np.column_stack([np.ones(n),v,v2]); c=(a/g-(1-a)/(1-g))[:,None]*p
    if kind=="rare": q=expit(-4.5+.5*w+.3*a); y=r.binomial(1,expit(-4.5+.5*w+.3*a+.8*a*v)).astype(float); q0=expit(-4.2+.0*w)
    elif kind=="binary": y=r.binomial(1,expit(.5*w+a*(.5+v))).astype(float); q0=np.full(n,.5)
    else: y=(.5+.05*w+.05*a*(1+v)+.05*r.normal(size=n)).clip(0,1); q0=.5+.05*w
    if kind=="smallres": q0=y+1e-6*r.normal(size=n); q0=q0.clip(.01,.99); y=y+0; y[v2==1]=q0[v2==1]+1e-9
    wt=np.exp(1.5*r.normal(size=n)) if kind=="weights" else np.ones(n); wt/=wt.mean()
    q0=np.broadcast_to(q0,(n,)).astype(float)
    return y,q0,p,c,g,wt,a
def one(t):
    kind,seed,metric=t; y,q0,p,c,g,wt,a=make(kind,seed)
    B=np.array([[1,50.,-1.1],[0,10,0],[0,0,3.4]]) ; out=[]
    for code in (np.eye(3),B):
        C=c@code; arms={1.:p@code/g[:,None],0.:-(p@code)/(1-g)[:,None]}
        sm=Submodel(C,arms,("a","b","c"),"effect_modification"); init=InitialFit(q0,{1.:q0,0.:q0})
        if metric=="newton": f=solve_fluctuation(y,init,sm,wt,warn=False)
        elif metric=="shipped": f=prototype.shipped(y,init,sm,wt,warn=False)
        else: prototype.METRIC=metric; f=prototype.solve(y,init,sm,wt)
        out.append((f.targeted.observed,f.converged,f.n_iter))
    return kind,metric,seed,out
if __name__=="__main__":
    ks=("binary","rare","overlap","weights","onerow","smallres"); ms=("newton","gram","sigma","info")
    R={}
    with Pool(4) as pl:
        for k,m,s,o in pl.imap_unordered(one,[(k,s,m) for k in ks for m in ms for s in range(40)],8): R[k,m,s]=o
    for k in ks:
        for m in ms:
            nw=[R[k,"newton",s] for s in range(40)]; me=[R[k,m,s] for s in range(40)]
            ok=[i for i in range(40) if nw[i][0][1]]
            gap=[np.abs(me[i][0][0]-nw[i][0][0]).max() for i in ok]; rec=[np.abs(x[0][0]-x[1][0]).max() for x in me]
            print(f"{k:9s}{m:7s} conv {sum(x[0][1] for x in me)}/40 recoded {sum(x[1][1] for x in me)}/40 | newton conv {len(ok)} | gap to newton max {max(gap,default=np.nan):.1e} | recoding moves max {max(rec):.1e} | steps med {np.median([x[0][2] for x in me]):.0f} max {max(x[0][2] for x in me)}")
