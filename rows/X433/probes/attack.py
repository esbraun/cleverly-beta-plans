import sys
from check import TMLE, ix, lr, h, np, pd, patch, warnings
from cleverly.estimators.serialize import dumps, loads
import importlib
tm=importlib.import_module("cleverly.estimators.tmle")
old=tm._with_arm_components
reach=h._ratio_reach

def wrap(est,ctx,family,records,**kw):
    if kw["grouped"] or kw["fold"] or "paf" not in est or None not in records:
        return old(est,ctx,family,records,**kw)
    n=len(records[None].population.rows)
    curves=[v.influence_curve/n for v in (ctx.means[ctx.reference],ctx.observed_mean)]
    noise=h._cluster_noise(np.zeros(n,int),np.arange(n),*curves,1,h.reference_quantile(.05))
    def calc(*a,**k):
        if not k and np.isnan(a[0][2]).any():
            k["noise"]=noise
        return reach(*a,**k)
    with patch.object(h,"_ratio_reach",calc):
        return old(est,ctx,family,records,**kw)

if __name__=="__main__":
    warnings.simplefilter("ignore")
    rng=np.random.default_rng([433928671,6,108,53,16])
    w,a=rng.binomial(1,.5,(2,2000))
    r=rng.binomial(1,np.where(a*w,.002,.9))
    y=rng.binomial(1,np.array([[.01,.30],[.05,.01]])[a,w])
    keys=("par","paf")
    for mode in "plain reverse zero scaled cluster ids repeat one nil".split():
        d=pd.DataFrame(dict(W=w,A=a,R=r,Y=np.where(r,y,np.nan)))
        options={}
        if mode=="reverse":
            d=d.iloc[::-1].reset_index(drop=True)
        if mode in ("zero","scaled"):
            d["wt"]=(np.arange(len(d))%13!=0)*(37. if mode=="scaled" else 1.)
            options["weights"]="wt"
        if mode in ("cluster","ids"):
            d["id"]=np.arange(len(d))//(4 if mode=="cluster" else 1)
            options["id"]="id"
        if mode in ("one","nil"):
            d.loc[d.R==1,"Y"]=float(mode=="one")
        try:
            with patch.object(tm,"_with_arm_components",old if "base" in sys.argv else wrap):
                f=TMLE(outcome_learner=ix(),treatment_learner=lr(),missingness_learner=ix(),
                       cross_fit=mode=="repeat",n_folds=5,repeats=3 if mode=="repeat" else 1,
                       simultaneous=False,random_state=71,estimands=keys).fit(
                           d,outcome="Y",treatment="A",delta="R",covariates=["W"],**options).single()
                x=f["paf"]
                assert loads(dumps(f))["paf"].ci==x.ci
                if mode=="plain":
                    replay,_=f.estimator.retarget(f.data,f.nuisance,estimands=keys)
                    print("replay",x.psi,replay["paf"].psi,x._added,replay["paf"]._added,x.ci,replay["paf"].ci)
                    for v in (x,replay["paf"]):
                        assert v._added==max(0.,v._contrast.bound-(v.node.node_variance if v.node else 0.))
                    assert x._contrast.mapped(-2).bound==4*x._contrast.bound
                print(mode,x.psi,x.ci,x.support.label)
        except Exception as exc:
            if mode not in ("one","nil"): raise
            print(mode,type(exc).__name__,str(exc)[:100])
    for k in (8,9):
        b=np.array([.5])
        print(k,h._moved_means(b,b,b,b,b,k*np.spacing(b)))
    for i in (1,-1):
        s=h._cluster_noise(np.array([0,1]),np.arange(2),np.array([.1,.1]),
                           np.array([.2,.2*i]),2,2.)
        print(i,s(np.full(2,.5),np.ones(2)))
