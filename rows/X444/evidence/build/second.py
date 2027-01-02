import warnings,runpy
import numpy as np
from cleverly.longitudinal.estimator import longitudinal_truncation_curve
globals().update({k:v for k,v in runpy.run_path("tmle/tests/unit/test_longitudinal_mixed_clusters.py").items() if not k.startswith("__")})
warnings.simplefilter("ignore")
d=panel()
for name,plan,frame,cls in [
 ("shift",(1,Shift(.2,cap=None)),d.assign(B=np.random.default_rng(74386924).normal(size=len(d))),LTMLE),
 ("gap2",(GAP,GAP),d.assign(A=np.where(d.g<8,2*(d.g%2),1),B=d.g%3),LTMLE),
 ("SDR",(1,Q),d,SDR),("IPW",(1,Q),d,SequentialIPW),("formula",(1,Q),d,ParametricGFormula),
 ("mixed",(1,Q),d,LTMLE),("gap",(GAP,Q),d.assign(A=np.where(d.g<8,2*(d.g%2),1)),LTMLE),
 ("tilt",(1,Incremental(2.)),d,IPSI),
 ("reverse",(Q,1),d.assign(B=(d.g%5<2).astype(int)),LTMLE)]:
 for mode in ["plain","weights","censor","repeats","boot","strata","independent","unsolved"]:
    df=frame.copy()
    options={}
    kw={}
    if name=="shift":
        kw["continuous_treatment"]=["B"]
        options.update(ratio="classifier",treatment_learner=LogisticRegression())
    if mode=="weights":
        df["w"]=np.where(d.g==0,2.,1.)
        kw["weights"]="w"
    if mode=="censor":
        df["C1"]=df["C2"]=(d.g>=2).astype(int)
        df.loc[d.g<2,["L","B","Y"]]=np.nan
        kw["censoring"]=["C1","C2"]
        options["censoring_learner"]=LogisticRegression()
    if mode=="repeats": options.update(n_folds=5,repeats=3)
    if mode=="boot": options["n_bootstrap"]=20
    if mode=="strata": kw["strata"]="W"
    if mode=="independent": kw["id"]=None
    if mode=="unsolved": options.update(max_iter=1,step_bound=1e-4)
    print(name,mode,end=" ",flush=True)
    try:
        r=fit(plan,frame=df,cls=cls,options=options,**kw)
        def facts(x):
            e=x.estimates[KEY]
            return e.effective_clusters,e.reference_df,e.inference
        print(facts(r),getattr(r,"converged",None),"boot",r.estimates[KEY].bootstrap is not None,end=" ")
        assert facts(loads(dumps(r)))==facts(r)
        print("saved",end=" ")
        rr=r.estimator.refit(r.data)
        print("refit",facts(rr),end=" ")
        if mode=="plain": print("plot",type(r.plot()).__name__,end=" ")
        z=longitudinal_truncation_curve(r,[.05,.1])
        print("replay",len(z),flush=True)
    except Exception as err:
        print(type(err).__name__,str(err)[:150],flush=True)

r=fit(frame=panel(2))
print("withheld plot",type(r.plot()).__name__,facts(r))
