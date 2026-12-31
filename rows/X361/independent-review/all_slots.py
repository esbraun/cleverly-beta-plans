"""python all_slots.py draws. In sample, the same number of quantile pieces in ALL THREE slots at once
(the plan's grid changes one slot at a time). Two laws, estimated and declared probabilities.
Run from any folder. Set TMLE to a cleverly-tmle checkout."""
import multiprocessing as mp
from crossfit import S,M,DRTMLE,np,log,K
from simple import law
from grid import Means,Shares
def one(a):
    nm,n,k,kn,s=a; r=np.random.default_rng([361777,s,n])
    if nm=="two": f,_=M.draw("two","binary",n,r); cov=["V","W"]
    else: f,_,cov=law("trial",n,r)
    kw=dict(guard=()) if k==0 else dict(zip(K,(Means(k),Shares(k),Means(k))))
    try:
        r=DRTMLE(outcome_learner=log(),treatment_learner=log(),cross_fit=False,simultaneous=False,estimands=("ate",),random_state=0,**kw).fit(f,outcome="Y",treatment="A",covariates=cov,treatment_probabilities={0:"p0",1:"p1"} if kn else None).single()
        e=r.estimates["ate"]; return [nm,n,k,kn,s,e.psi,e.plugin_std_error,*e.ci,int(e.support.label=="supported")]
    except Exception as x: return [nm,n,k,kn,s,None,None,None,None,type(x).__name__]
if __name__=="__main__":
    import sys
    t=S.truth("two"); T=dict(two=t[1]-t[0],trial=t[1]-t[0])   # same outcome law and covariates, another assignment
    J=[(nm,n,k,kn,s) for nm in T for n in (300,500,1000) for k in (0,4,10,20) for kn in (0,1) if k or not kn for s in range(int(sys.argv[1]))]
    with mp.Pool(4) as p: R=M.pd.DataFrame(p.map(one,J,10),columns="law n k declared s psi se lo hi supported".split())
    R.to_csv("all_slots.csv",index=False,lineterminator="\n")
    for key,g in R.groupby(["law","declared","n","k"]):
        o=g.dropna(subset=["psi"]); h=(o.lo<=T[key[0]])&(T[key[0]]<=o.hi); u=o.supported==1
        print(*key,"fits",len(o),"ATE cov %.3f"%h.mean(),"SE/SD %.3f"%(o.se.mean()/o.psi.std()),"supported",int(u.sum()),"hits",int((h&u).sum()))
