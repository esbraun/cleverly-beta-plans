import warnings,time
from replay3 import *
from trial3 import install
from cleverly import ReplicateDesign
from cleverly.estimators.serialize import dumps,loads
from check3 import mark
from joblib import parallel_config

def show(tag,x,save=False):
    msg=lambda y:[w.message for w in y.fit_warnings if "Bounded variance" in w.message]
    print(tag,x.converged,msg(x),[(round(e.psi,6),round(e.std_error,7) if e.supplies_inference else e.inference) for e in x.estimates.values()],flush=True)
    if save:
        y=loads(dumps(x))
        print("saved",msg(y)==msg(x),"summary","Bounded variance" in str(y.summary()))
        print("refit",msg(y.estimator.refit(y.data)))
def pool():
    r=np.random.default_rng(400)
    i=np.arange(96)
    w=r.normal(size=len(i))
    y=r.binomial(1,.30,len(i))
    d=pd.DataFrame(dict(g=i//12,w=w,a=i%2,y=y,z=np.maximum(y,r.binomial(1,.06,len(i)))))
    x=LTMLE({"one":[1]},n_folds=1,random_state=0,isotonic=True,horizons=[1,2],
        treatment_learner=LogisticRegression(),outcome_learner=LinearRegression(),
        node_bounds={1:(0.,.36)},cluster_variance="jackknife").fit(
        d,baseline=["w"],treatment="a",outcome=["y","z"],id="g")
    show("pool",x)
def rep():
    i=np.arange(144)
    for seed in range(393,441):
        r=np.random.default_rng(seed)
        d=pd.DataFrame(dict(w=r.normal(size=144),a=i%2,wt=1.))
        d["y"]=r.binomial(1,np.where(d.a,.07,.32))
        if d.y[1::2].iloc[:36].sum()>=2 or d.y[1::2].sum()<4: continue
        names=tuple("r"+str(k) for k in range(12))
        for k,n in enumerate(names): d[n]=(i//12!=k)*12/11
        d["extra"]=2.*(i<72)
        for mse in (True,False):
            for scale in (None,0.,1.):
                pad=int(scale is not None)
                rw=ReplicateDesign(names+("extra",)*pad,"other",scale=11/12,
                    rscales=(1.,)*12+(scale,)*pad,degf=11,mse=mse)
                data=LongitudinalData.from_frame(d,baseline=["w"],treatment=["a"],
                    outcome="y",weights="wt",replicates=rw)
                x=LTMLE({"one":[1]},n_folds=1,random_state=0,
                    outcome_learner=LinearRegression(),treatment_learner=LogisticRegression(),
                    node_bounds={1:(.03,1.)},replicate_variance="refit").fit(data)
                show((seed,mse,scale),x)
        break
if __name__=="__main__":
    start=time.process_time()
    warnings.simplefilter("ignore")
    install()
    for name,opts in [("one",{}),("range",dict(node_bounds={1:(0.,1.)})),
        ("cap",dict(step_bound=1e-5,max_iter=1)),("ic",dict(cluster_variance="influence_curve")),
        ("parallel",dict(n_jobs=2)),("fold",dict(n_folds=2)),("repeat",dict(repeats=2))]:
        try:
            with parallel_config(backend="threading"):
                est,d=case(90000,**opts)
                show(name,est.fit(d),name=="one")
        except Exception as exc: print(name,type(exc).__name__,str(exc)[:130])
    for opts in ({},{"regimens":{"zero":[0],"one":[1]}},{"targeting":"one_step"}):
        est,d=case(412,True,**opts)
        show(str(opts),est.fit(d))
    pool()
    rep()
    print("CPU s",time.process_time()-start)
