"""X356: the last coefficient by coding of the basis alone (times B; every other input is the same bits), in SEs, in the user's basis and in the canonical one.
python coding.py [seeds] [kinds: linear,tree,default] [n]. Terms: 2 = (1, V), 3 = (1, V, W)."""
import sys,warnings,numpy as np
from multiprocessing import Pool
import canon as C,size as S
M3=np.array([[1.,.3,-2],[.5,1,.4],[-.2,.7,1.5]])
BS={2:{"own":np.eye(2),"50+10V":np.array([[1.,50],[0,10]]),"V/100":np.diag([1.,.01]),"mixed":np.array([[1.,.6],[-.4,1.]])},3:{"own":np.eye(3),"shifted":np.array([[1.,50,-3],[0,10,0],[0,0,.1]]),"mixed":M3}}
def go(t):
    kind,law,mod,p,guard,seed,n=t;f=S.frame(seed,n,law,mod);f.pop("G");cols=["V","W"][:p-1];out={}
    for basis in("mix","canon"):
        for k,B in BS[p].items():
            C.CFG.update(BASIS=basis,B=B,DIGITS=10)
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                try: r=S.DRTMLE(outcome_learner=S.LinearRegression(),treatment_learner=S.LogisticRegression(C=np.inf),cross_fit=False,simultaneous=False,q_bounds=(-15.,35.),random_state=0,guard=guard,effect_modification=S.EffectModification(S.Linear(cols),S.Modifiers(cols),"difference"),**(S.learners(kind) if kind!="default" else dict(reduced_outcome_learner=None))).fit(f,outcome="Y",treatment="A",covariates=["V","W"]).single()
                except Exception as z: return t,type(z).__name__+": "+str(z)[:200]
            es=list(r.estimates.values());T=C.LAST["T"];b=T@np.array([e.psi for e in es]);ic=np.column_stack([e.influence_curve for e in es])@T.T
            out[basis,k]=(b[-1],ic[:,-1].std(ddof=1)/np.sqrt(n),next(iter(r.fluctuations.values())).reduction.exit_reason)
    return t,out
if __name__=="__main__":
    s=int(sys.argv[1]);K=sys.argv[2].split(",");n=int(sys.argv[3]) if len(sys.argv)>3 else 600;R={}
    with Pool(4) as pl:
        for t,o in pl.imap(go,[(k,l,m,p,("Q","g"),i,n) for k in K for l in("both","q_wrong","g_wrong") for m,p in(("normal",2),("binary",2),("normal",3)) for i in range(s)]): R.setdefault(t[:4],[]).append(o)
    for k,v in R.items():
        bad=[o for o in v if isinstance(o,str)];v=[o for o in v if not isinstance(o,str)]
        if bad: print(*k,"failed",len(bad),bad[0])
        if not v: continue
        line=[]
        for b in("mix","canon"):
            m=[np.ptp([x[0] for q,x in o.items() if q[0]==b])/o["mix","own"][1] for o in v];line.append(f"{'user' if b=='mix' else 'canonical'} basis: median {np.median(m):.1e} max {max(m):.1e}")
        sm=[max(x[1] for q,x in o.items() if q[0]=="mix")/min(x[1] for q,x in o.items() if q[0]=="mix") for o in v]
        print(*k,*line,f"| SE ratio over codings, user: max {max(sm):.2f}",{x[2] for o in v for x in o.values()},flush=True)
