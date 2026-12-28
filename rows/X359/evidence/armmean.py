"""X359: does the arm-mean contrast share the fault? Shipped DRTMLE(estimands=("ate",)), declared mechanism, in sample, laws of measure.py, by guard.
python armmean.py draws first_seed law outcome learners sizes"""
import sys;import measure as M,numpy as np,warnings
from multiprocessing import Pool
from cleverly.estimators import DRTMLE
from sklearn.linear_model import LinearRegression,LogisticRegression
G=dict(tmle=(),dr=("Q","g"),Q=("Q",),g=("g",))
def go(t):
    law,out,k,n,s=t;f,_=M.draw(law,out,n,np.random.default_rng([s,n]));o={};warnings.simplefilter("ignore")
    for a,g in G.items():
        r=DRTMLE(outcome_learner=LogisticRegression(C=np.inf,max_iter=2000) if out=="binary" else LinearRegression(),cross_fit=False,simultaneous=False,random_state=0,estimands=("ate",),guard=g,**(M.reduced(k) if g else {})).fit(f,outcome="Y",treatment="A",covariates=["V","W"],treatment_probabilities={0:"p0",1:"p1"}).single()
        e=next(iter(r.estimates.values()));o[a]=(e.psi,e.plugin_std_error,all(x.passed for x in M.score_check(r).rows if x.kind not in("identity","diagnostic")))
    return (k,n),o
if __name__=="__main__":
    m,s0=map(int,sys.argv[1:3]);law,out=sys.argv[3:5];R={}
    b=1. if out!="binary" else np.mean([M.draw(law,out,10**6,np.random.default_rng(i))[1].mean() for i in range(8)])
    with Pool(4) as p:
        for k,o in p.imap_unordered(go,[(law,out,k,int(n),s0+s) for k in sys.argv[5].split(",") for n in sys.argv[6].split(",") for s in range(m)],4):
            for a,v in o.items(): R.setdefault((k,a),[]).append(v)
    for k,v in sorted(R.items()): v=np.array(v,float);d=v[:,0]-b;print(law,out,*k,f"n={len(v)} cover {(abs(d)<1.96*v[:,1]).mean():.3f} bias/sd {d.mean()/d.std():.3f} SD {d.std():.4f} SE/SD {v[:,1].mean()/d.std():.3f} score_check fails {1-v[:,2].mean():.2f}",flush=True)
