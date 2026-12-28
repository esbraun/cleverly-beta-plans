import sys; part=sys.argv[1]; sys.argv=["x","none","none"]
src=open("diff.py").read(); exec(src[:src.index('if __name__')])
from cleverly.interventions import Stochastic
LT,S=L.LTMLE,L.SDR
if part=="basecat":
    for E in (LT,S):
        for sc in ("cat@2","cat@1,2","dose@2","mixed@2"):
            for ratio in ([None] if sc.startswith("cat") else ["density","classifier"]):
                compare(E,sc,"end",ratio)
        compare(E,"cat@1,2","surv")
        # same branch count and probabilities: the only dose cases base could get right
        SCEN["dose-det"]=dict(tr=["A1","D2","A3"],ct=["D2"],sets={1:(Shift(.5,cap=None),Shift(-.4,cap=None),Shift(.2,cap=None),Shift(-.1,cap=None))})
        SCEN["dose-mix-same-p"]=dict(tr=["A1","D2","A3"],ct=["D2"],sets={1:(dmix(.3),)*4})
        SCEN["dose-mix-diff-p"]=dict(tr=["A1","D2","A3"],ct=["D2"],sets={1:(dmix(.3),dmix(.8))*2})
        SCEN["mixed-det"]=dict(tr=["A1",["A2","D2"],"A3"],ct=["D2"],sets={1:(MIX[0],MIX[1])*2})
        for sc in ("dose-det","dose-mix-same-p","dose-mix-diff-p","mixed-det"):
            for ratio in ("density","classifier"): compare(E,sc,"end",ratio)
if part=="cens":
    for E in (LT,S):
        for sc in ("cat@2","cat@1,2","dose@2","mixed@2"): compare(E,sc,"cens")
if part=="jack":
    calls=[0]
    for kw in ({}, {"cluster_variance":"jackknife"}):
        n_=[0]
        def f(fr,n_=n_):
            n_[0]+=1; return CAT[(n_[0]-1)%4]
        it=L.DynamicRegimen("q",(keep,FittedPolicy("f",fit=f,target="fold_average"),keep))
        r=LT([it],outcome_learner=LinearRegression(),pseudo_learner=LinearRegression(),treatment_learner=LogisticRegression(),n_folds=4,q_bounds=(-8.,12.),random_state=0,simultaneous=False,**kw).fit(D,treatment=["A1","A2","A3"],baseline=["W"],time_varying=[[],["L2"],["L3"]],outcome="Y",id="cl")
        e=next(iter(r.estimates.values())); print(kw,"fit calls",n_[0],e.psi,e.plugin_std_error,e.std_error if hasattr(e,"std_error") else "",e.inference); 
if part=="hazard":
    d=D[["W"]].copy(); d["A1"]=D.A1
    for t in (1,2,3): d[f"Y{t}"]=D[f"Y{t}"]
    for E,kw in ((LT,dict(survival_model="hazard",targeting="one_step",treatment_learner=LogisticRegression())),(LT,dict(survival_model="hazard",treatment_learner=LogisticRegression())),(L.SurvivalCTMLE,{}),(L.SurvivalDRTMLE,dict(treatment_learner=LogisticRegression()))):
        try:
            r=E([L.DynamicRegimen("q",(fp(CAT),))],outcome_learner=LogisticRegression(),n_folds=4,random_state=0,**kw).fit(d,treatment="A1",baseline=["W"],outcome=("Y1","Y2","Y3")); print("RAN",E.__name__,kw)
        except Exception as e: print(E.__name__,kw,type(e).__name__,str(e)[:200])
if part=="stoch":
    for nm,q in (("draw",lambda h:np.tile([.2,.3,.5],(len(h),1))),("point",lambda h:np.tile([0.,1.,0.],(len(h),1)))):
        old=keep; st=Stochastic(q,nm,density_kind="known")
        def run2(E,pol):
            return E([L.DynamicRegimen("q",(st,fp(pol),keep)),L.DynamicRegimen("nat",(keep,keep,keep))],reference="nat",outcome_learner=LinearRegression(),pseudo_learner=LinearRegression(),treatment_learner=LogisticRegression(max_iter=1000),n_folds=4,q_bounds=(-8.,12.),random_state=0).fit(D,treatment=["A1","A2","A3"],baseline=["W"],time_varying=[[],["L2"],["L3"]],outcome="Y")
        for E in (LT,S):
            r=run2(E,CAT); own=np.asarray(r.folds.assignment); w=0; 
            for k in range(4):
                g=run2(E,(CAT[k],)*4)
                for key in r.fits:
                    a,b=arrays(r.fits[key]),arrays(g.fits[key])
                    for nn in a: w=max(w,float(np.nanmax(np.abs(a[nn][own==k]-b[nn][own==k]))) if not (nn in("ic",) and "nat" in str(key) ) else 0)
            print(E.__name__,nm,"worst",w,{k:round(e.psi,4) for k,e in r.estimates.items()})
