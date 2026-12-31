"""python screen.py tag count first known|estimated learner...  (law two binary)."""
from reproduce import M, np, DRTMLE, csv, Path, sys, warnings
from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import SplineTransformer
from scipy.special import expit
import time

def reduced(k):
    d=M.reduced("cubic" if k.startswith(("s","r")) else k)
    if k.startswith(("s","r")):
        d["reduced_outcome_learner" if k.startswith("s") else "reduced_mechanism_residual_learner"]=make_pipeline(
            SplineTransformer(n_knots=int(k[1:])+1,degree=0,knots="quantile",extrapolation="continue"),
            LinearRegression(fit_intercept=False))
    return d

def truth(law):
    x,w=np.polynomial.hermite.hermgauss(100)
    v=x[:,None]*np.sqrt(2)
    u=v.T
    return np.array([np.sum(np.outer(w,w)*expit((1+(law=="strong"))*(.5*v+.5*u+.75*v*u+a*(.5+.5*v+.25*u))))/np.pi for a in [0,1]])

def fit(f,k,known,**kw):
    log=lambda:LogisticRegression(C=np.inf,max_iter=2000)
    settings=dict(outcome_learner=log(),treatment_learner=log(),cross_fit=False,simultaneous=False,
                  estimands=("ey0","ey1","ate"),random_state=0,**reduced(k))
    return DRTMLE(**(settings|kw)).fit(f,outcome="Y",treatment="A",covariates=["V","W"],
             treatment_probabilities={0:"p0",1:"p1"} if known else None).single()

def run(tag,m,start,mode,*ks):
    t=truth("two")
    print(t,flush=True)
    p=Path(tag+".csv")
    done=set()
    if p.exists():
        with p.open() as h:
            for row in csv.DictReader(h):
                if row["target"]=="end": done.add((int(row["seed"]),row["k"]))
    with p.open("a",newline="") as h:
        out=csv.writer(h,lineterminator="\n")
        if not h.tell(): out.writerow("seed k target psi se lo hi hit label status warn score cpu".split())
        for s in range(int(start),int(start)+int(m)):
            f,_=M.draw("two","binary",1000,np.random.default_rng([s,1000]))
            for k in ks:
                if (s,k) in done: continue
                with warnings.catch_warnings(record=True) as w:
                    warnings.simplefilter("always")
                    c=time.process_time()
                    r=fit(f,k,mode=="known")
                    c=time.process_time()-c
                    ok=all(x.passed for x in M.score_check(r).rows if x.kind not in ("identity","diagnostic"))
                    for key,e in r.estimates.items():
                        b={"ey0":t[0],"ey1":t[1],"ate":t[1]-t[0]}[key]
                        try: l,u=e.ci
                        except Exception: l=u=np.nan
                        out.writerow([s,k,key,e.psi,e.plugin_std_error,l,u,int(l<=b<=u),e.support.label,
                                      e.inference,"|".join(sorted({x.category.__name__ for x in w})),int(ok),c])
                        if s==int(start): print(k,key,e.psi,l,u,e.support.label,str(e.support.reason)[:120],round(c,3),flush=True)
                    out.writerow([s,k,"end"])
                    h.flush()
if __name__=="__main__": run(*sys.argv[1:])
