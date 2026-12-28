"""B1: a fitted tilt whose signed terms cancel in the mean and not in a coefficient."""
from common import *
def tilt(*o): return Incremental({i: float(v) for i, v in enumerate(o)})
plans={"t":DynamicRegimen("t",(Incremental(1.),tilt(1,3,2))),"n":DynamicRegimen("n",(Incremental(1.),tilt(1,1,1)))}
def frame(shift=0):
    f=table({(0,0):500,(0,1):500,(1,0):100,(1,1):100,(1,2):800})
    f.loc[:999,"W"]=np.r_[np.zeros(450),np.ones(50+shift),np.zeros(50-shift),np.ones(450)] if shift>=0 else None
    return f
def fit(o,f,tl=None):
    return quiet(lambda: IPSI(plans,msm=interaction_model({"t":1.,"n":0.}),
      **settings(**(ITERATED|dict(outcome_learner=o,treatment_learner=tl or DummyClassifier())))).fit(f,outcome="Y",treatment=["A1","A2"],baseline=["W"],time_varying=[[],[]]))
at=lambda x:(x[:,1]==0)&(x[:,3]==1)
for shift in (0,1,5,20):
    f=frame(shift); r=fit(logistic(),f)
    print("rows moved",shift,"shares",[m.unseen_history.share for m in r.msm_fits[0].fits])
    for e in r.estimates.values():
        print("  ",e.name,round(e.psi,5),"se",round(e.plugin_std_error,5),e.inference,"B",None if e.unseen is None else round(e.unseen.shift/e.plugin_std_error,3))
f=frame(0)
print("refit moves per unit",model_moves(lambda o:fit(o,f),[at]))
r=fit(Moved(at),f); 
for eps in (.2,-.2):
    m=fit(Moved(at,eps),f); print(eps,(m["msm_regimen[z:W]"].psi-r["msm_regimen[z:W]"].psi)/r["msm_regimen[z:W]"].plugin_std_error,"SE")
r=fit(logistic(),f,logistic()); print("logistic treatment learner",[m.unseen_history.share for m in r.msm_fits[0].fits],[(e.name,e.inference) for e in r.estimates.values()])
