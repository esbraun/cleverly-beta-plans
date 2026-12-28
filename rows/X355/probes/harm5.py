"""Harm by B, reported limits. Law L: late start, share varied. Law F: finding 1, risk in the empty history moved by delta. harm5.py MODEL DRAWS PROCS"""
import sys; import proto3 as z
from late2 import *
from concurrent.futures import ProcessPoolExecutor
def qq(h): p=np.where(np.asarray(h["A1"])==0,.8*np.asarray(h["W"]),.5); return np.c_[1-p,p]
F=DynamicRegimen("x",(mk(.5,.3,.8).plan[0],Stochastic(qq,"b",density_kind="known")))
def one(a):
    L,n,v,m,s=a; kw=dict(survival_model="hazard",targeting="iterative") if m=="hazard" else dict(pseudo_learner=LinearRegression())
    if L=="L":
        l=min(v/(.45*n**.5/2),.95); d=draw_c(n,s); r=fitc(d,mk(.5,l,.8),m,simultaneous=False); t=truth(.5,l,.8); e=r.estimates["risk_regimen[late @ t=3]"]; hz=3
    else:
        g=np.random.default_rng(s); w=np.arange(n)%2; A=(g.random(n)<np.where(w,.98,.3)).astype(int); b=A*g.integers(0,2,n); y=g.binomial(1,.05,n); vv=g.binomial(1,.18,n)
        d=pd.DataFrame(dict(W=w,A1=A,A2=np.where(y,np.nan,b),Y1=y,Y2=np.maximum(y,vv))); r=LTMLE({"x":F},horizons=[2],outcome_learner=lr(),treatment_learner=lr(),n_folds=1,random_state=0,simultaneous=False,**kw).fit(d,outcome=["Y1","Y2"],treatment=["A1","A2"],baseline=["W"]); t=.05+.95*.18+.19*v; e=next(iter(r.estimates.values())); hz=2
    B=[x for x in z.read(r,d[["W"]].values) if x[2]==hz][0]; c=e.ci
    return L,n,v,m,B[3],B[4],(e.psi-t)/e.plugin_std_error,float(c[0]<=t<=c[1]) if c is not None else np.nan
if __name__=="__main__":
    m=sys.argv[1]; k=int(sys.argv[2]); J=[("L",n,v,m,s) for n in (300,1000,4000) for v in (.12,.2,.4,.8) for s in range(k)]+[("F",n,v,m,s) for n in (500,2000) for v in (0.,.1,.2) for s in range(k)]
    with ProcessPoolExecutor(int(sys.argv[3])) as e: R=pd.DataFrame(list(e.map(one,J,chunksize=4)),columns="L n v m U B z cov".split())
    R.to_csv(f"harm5_{m}.csv"); R["b"]=pd.cut(R.B,[-1,.25,.5,1,2,3,99],right=False).astype(str); print(m); print(R[R.L=="L"].groupby(["n","b"]).agg(B=("B","mean"),z=("z","mean"),cov=("cov","mean"),N=("cov","count")).round(2).to_string()); print(R[R.L=="F"].groupby(["n","v"]).agg(U=("U","mean"),B=("B","mean"),Bmin=("B","min"),z=("z","mean"),cov=("cov","mean"),N=("cov","count")).round(3).to_string())
