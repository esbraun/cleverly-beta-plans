import sys; sys.path.insert(0,"/tmp/x237-review")
import s; from s import *
from cleverly.learners.parametric import ParametricOutcome
D={"armint-n4000-p39-pa0.05":("ai",4000,39,.05),"armint-n4000-p39-pa0.10":("ai",4000,39,.10),"armint-n4000-p39-pa0.50":("ai",4000,39,.5),
"mechonly-n1000-p100":("mo",1000,100,0),"mechonly-n500-p50":("mo",500,50,0),"wt.8-n2000-p31":("wt",2000,31,0),"wt.8-n2000-p31-unbdd":("wt",2000,31,1)}
def one(arg):
    name,i=arg; kind,n,p,o=D[name]; rng=np.random.default_rng([98,list(D).index(name),i]); fk={}
    x=rng.normal(size=(n,p)); G=DummyClassifier(strategy="prior"); t=.10
    if kind=="ai": a=(rng.random(n)<o).astype(int); Q=ParametricOutcome(features="arm_interactions")
    elif kind=="mo": a=rng.binomial(1,.5,n); Q=DummyClassifier(strategy="prior"); G=GLM()
    else: a=rng.binomial(1,.5,n); Q=GLM()
    y=(rng.random(n)<.35+.10*a).astype(int)
    f=pd.DataFrame(x,columns=[f"W{j}" for j in range(p)]); cov=list(f); f["A"]=a; f["Y"]=y
    if kind=="wt": w=np.exp(.4724*rng.normal(size=n)); f["w"]=w/w.mean(); fk["weights"]="w"
    r=dict(cell=name)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        try:
            e=TMLE(outcome_learner=Q,treatment_learner=G,estimands=("ate",),reference=0,random_state=i,simultaneous=False,cross_fit=False,n_jobs=1).fit(f,outcome="Y",treatment="A",covariates=cov,**fk).single()["ate"]
            r.update(err=e.psi-t,se=e.std_error,lab=e.support.label,row=e.support.row,st=e.inference,reason=e.support.reason,hit=bool(e.ci[0]<=t<=e.ci[1]) if e.supplies_inference else None)
        except Exception as z: r["fail"]=repr(z)[:200]
    return r
if __name__=="__main__":
    m=int(sys.argv[1])
    with ProcessPoolExecutor(2) as ex:
        for c in sys.argv[2:] or D:
            t0=time.time(); d=pd.DataFrame(ex.map(one,[(c,i) for i in range(m)],chunksize=4))
            if "err" not in d: print(c,"FAIL",d.fail.iloc[0]); continue
            g=d[d.err.notna()]; h=g.hit.dropna().astype(float); r=np.sqrt((g.se**2).mean())/g.err.std(); q=g[g.lab=="supported"]
            print(f"{c} m={len(g)} cover={h.mean():.3f}({np.sqrt(h.mean()*(1-h.mean())/len(h)):.3f}) SE/SD={r:.3f} supported={len(q)/len(g):.2f} cover|supp={q.hit.astype(float).mean() if len(q) else float('nan'):.3f} row={g.row.iloc[0]} {dict(g.st.value_counts())} fail={len(d)-len(g)} {time.time()-t0:.0f}s",flush=True)
