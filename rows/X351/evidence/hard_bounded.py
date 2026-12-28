"""Wide risks, and the bounded iterative walk (line search, bound 0.05) under each metric; iterations needed and gap to Newton."""
import sys,numpy as np,warnings
warnings.simplefilter("ignore")
from multiprocessing import Pool
from scipy.special import expit,logit
import hard,prototype
from cleverly.fluctuation import InitialFit,solve_fluctuation
from cleverly.fluctuation.submodel import Submodel
from cleverly.fluctuation.iterative import _bounded_step,apply_logistic
from cleverly.fluctuation import _score as S
_m=hard.make
def make(kind,seed):
    if kind!="wide": return _m(kind,seed)
    y,q0,p,c,g,wt,a=_m("overlap",seed); r=np.random.default_rng(1000+seed); n=len(y); v=p[:,1]
    eta=-3+2*v+a*(.5+.5*v); return r.binomial(1,expit(eta)).astype(float),expit(-3+2.2*v),p,c,g,wt,a
def bounded(y,init,sm,wt,metric,delta=.05,cap=2000):
    cur=init.shrunk(.9995);n=len(y);m=np.ones(n,bool)
    base={"raw":None,"gram":wt,"info":wt*cur.observed*(1-cur.observed)}[metric]
    T=np.eye(sm.dim) if base is None else prototype.whiten(sm.observed,base); sc=S.score_scale(sm.observed,wt,m)
    for k in range(cap+1):
        s=S.score_columns(y,cur.observed,sm.observed,wt,m)
        if S.relative_score(s,sc)<=1e-10: return cur.observed,True,k
        st,_=_bounded_step(sm.observed@T,y,logit(cur.observed),wt,T.T@s,delta,True)
        cur=apply_logistic(cur,sm,T@st,.9995)
    return cur.observed,False,k
def one(t):
    kind,seed,route,metric=t; y,q0,p,c,g,wt,a=make(kind,seed); out=[]
    for code in (np.eye(3),np.array([[1,50.,-1.1],[0,10,0],[0,0,3.4]])):
        sm=Submodel(c@code,{1.:p@code/g[:,None],0.:-(p@code)/(1-g)[:,None]},("a","b","c"),"effect_modification"); init=InitialFit(q0,{1.:q0,0.:q0})
        if metric=="newton": f=solve_fluctuation(y,init,sm,wt,warn=False);o=(f.targeted.observed,f.converged,f.n_iter)
        elif route=="walk": prototype.METRIC=metric;f=prototype.solve(y,init,sm,wt);o=(f.targeted.observed,f.converged,f.n_iter)
        else: o=bounded(y,init,sm,wt,metric)
        out.append(o)
    return t,out
if __name__=="__main__":
    N=16; J=[("wide",s,"walk",m) for m in("newton","gram","info") for s in range(N)]+[(k,s,"bound",m) for k in("binary","rare","overlap","weights","wide") for m in("raw","gram","info") for s in range(N)]+[(k,s,"bound","newton") for k in("binary","rare","overlap","weights") for s in range(N)]
    R={}
    with Pool(4) as pl:
        for t,o in pl.imap_unordered(one,J,4): R[t]=o
    for (k,ro,m) in dict.fromkeys((j[0],j[2],j[3]) for j in J):
        if m=="newton": continue
        me=[R[k,s,ro,m] for s in range(N)]; nw=[R[k,s,"walk" if k=="wide" else "bound","newton"] for s in range(N)]
        print(f"{ro:6s}{k:8s}{m:5s} conv {sum(x[0][1] for x in me)},{sum(x[1][1] for x in me)}/{N} gap {max(np.abs(a[0][0]-b[0][0]).max() for a,b in zip(me,nw)):.0e} recoding moves {max(np.abs(x[0][0]-x[1][0]).max() for x in me):.0e} steps med {np.median([x[0][2] for x in me]):.0f} max {max(max(x[0][2],x[1][2]) for x in me)}")
