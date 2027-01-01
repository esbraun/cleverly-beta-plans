from check import t,direct,np,pd
from cleverly.estimators.serialize import dumps,loads
from cleverly.riesz import diagnostics as diag,dictionary as dic,min_distance as md
import warnings,hashlib
warnings.simplefilter("ignore")
c,d,l=t["c"],t["direct"],t["nested"]
def lr():
    return t["StandardizedLogistic"](C=np.inf,tol=1e-11,max_iter=5000)
def run(case):
    data=d._arm_law(600,938174622)[0]
    design=dict(weights="wt",cluster="id")
    target=getattr(c,case,c.ATE)()
    opts=dict(n_folds=3,representer=direct(penalty=.75))
    panel=case.startswith("panel")
    if panel:
        data=l.make_longitudinal(n=1500,seed=938174622)[0]
        target=l.CONTRAST if case=="panel" else l.RegimeMean({"always":1})
        design=l.LongitudinalTreatment(outcome="Y",treatment=["A1","A2"],baseline=["W1","W2"],
            time_varying=[[],["L2"]],censoring=["C1","C2"],**design)
    if case=="policy":
        data=d._dose_law(600,938174622)
        design.update(treatment="D",treatment_kind="continuous",treatment_support=d.DOSE_SUPPORT)
        target=d.ModifiedTreatmentPolicy([d.Shift(x,cap=None,name=str(i)) for i,x in enumerate([.5,-.2])])
    if case=="mar":
        data["R"]=(np.arange(len(data))%5!=0).astype(float)
        data.loc[data.R==0,"Y"]=np.nan
        design.update(missingness="R")
    if case=="constant":
        data.Y=1.
    if case=="analytic":
        opts.update(representer=t["AnalyticRepresenter"](),treatment_learner=lr())
    if case=="cv":
        opts.update(representer=direct(),repeats=3)
    if case=="appendix":
        opts.update(representer=direct(tuning="appendix"))
    data["wt"]=1.+np.arange(len(data))%3
    data["id"]=np.arange(len(data))//3
    p=pd.concat([data,data.iloc[:60].assign(wt=0.)],ignore_index=True)
    def fit(f):
        if panel:
            return c.CausalStudy(f,design=design).identify(target).estimate(
                method="riesz_tmle",random_state=5,simultaneous=False,**l.PANEL_LEARNERS,**opts)
        return d._fit(f,target,design=design,learner=lr(),**opts)
    a,b=fit(data),fit(p)
    def points(r):
        return np.array([e.psi for e in r.estimates.values()])
    print(case,list(a.estimates),hashlib.sha256(points(a).tobytes()).hexdigest()[:10],points(b)-points(a))
    np.testing.assert_array_equal(points(b),points(loads(dumps(b))))
    if case=="ATE":
        for name,r in [("refit",b.estimator.refit(b.data)),("units",fit(p.assign(wt=p.wt*8))),
                       ("reverse",fit(p.iloc[::-1].reset_index(drop=True)))]:
            print(name,points(r)-points(b))
for case in "ATE RiskRatio OddsRatio CounterfactualMean policy mar panel panelMean constant analytic cv appendix".split():
    try:
        run(case)
    except Exception as exc:
        print(case,type(exc).__name__,str(exc)[:180])
for k in (1000,1001,3124,3125):
    print(k,dic.terms_per_column(k),md.penalty_level(k,17,.75,.1))
w=np.r_[np.ones(100),np.zeros(901)]
print(diag.tails(np.ones_like(w),w>=0,w),diag.tails(np.ones_like(w),w>0,w))
print(dic.history_kinds(np.array([[0.],[1.],[2.]]),np.array([True,True,False])))
