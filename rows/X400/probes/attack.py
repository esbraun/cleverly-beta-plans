from time import process_time
from reproduce import make, f, name, cols, warnings
from oracle import clash
from cleverly.estimators.serialize import dumps, loads
from tests.unit import test_mediation_incremental as med
from tests.unit import test_continuous_survival_functionals as ct
from cleverly.longitudinal.estimator import restriction
from cleverly.survival.result import risk_names, restricted_name, contrast_name
import numpy as np

warnings.simplefilter("ignore")
start = process_time()
for labs in (("up","down"), ("natural","down"), ("x","x|natural mediator")):
    engine = med.MediationTMLE(functional="incremental", cross_fit=False, random_state=17,
        interventions=tuple(med.Incremental(d,name=l) for d,l in zip(med.law_module.DELTAS,labs)),
        g_bounds=1e-6, tol=1e-13, **med.oracle_learners(""))
    data = med._data("no_z")
    try:
        engine._planned_fits(data)
        print("preview",labs)
        r=engine.fit(data)
        print([(k,round(x.psi,7),x.support.label) for k,x in r.estimates.items()])
    except Exception as err:
        print(type(err), str(err)[:300])
for causes in (("c","b, c"), ("c","b vs a, c"), ("c","d")):
    arms=("a","a, b")
    times=(0.5,1.)
    ns=risk_names(arms,causes,times)
    print("risk",len(ns),len(set(ns)))
    for a in (*arms,"a, b vs a"):
        for c in causes:
            ns.append(restricted_name("rmtl_regimen",a,c,1.5))
    print("plus lost",len(ns),len(set(ns)))
    engine=ct.ContinuousSurvivalTMLE(times,restricted_horizons=(1.5,),cross_fit=False,
        random_state=0,simultaneous=True,n_multiplier=200,causes=dict(enumerate(causes,1)),
        arms=dict(zip(arms,(0,1))))
    try:
        frame=ct._sample()
        args=dict(time="time",event="event",treatment="Z",baseline=["X3"])
        engine._planned_fits(frame,**args)
        print("preview",causes)
        print("stored",len(engine.fit(frame,**args).estimates))
    except Exception as err:
        print(type(err), str(err)[:300])
for label in (name,"safe vs label"):
    for weighted in (False,True):
        df=f.assign(w=(np.arange(len(f))%7!=0).astype(float),group=np.arange(len(f))//2)
        extra=dict(id="group",weights="w") if weighted else {}
        try:
            r=make(label,repeats=2,simultaneous=True,restricted_horizons=(2,3)).fit(df,**cols,**extra)
            saved=loads(dumps(r))
            print(label,weighted,len(saved.restricted_index),len(saved.repeats),
                  [len(d.estimates) for d in saved.repeats])
            x=saved.rmst(label,3)
            print(x.psi,saved.estimates[x.name].psi)
        except Exception as err:
            print(type(err), str(err)[:300])
for grid in ((1.,2.),(7.,14.)):
    print(restriction(grid[-1],2,grid,"RMST"))
print(process_time()-start)
