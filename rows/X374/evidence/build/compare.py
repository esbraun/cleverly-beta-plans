"""Compare public records and solver states using each checkout's own imports."""
import dataclasses as dc, hashlib, warnings, struct
import numpy as np
from tests.unit import test_projection_basis as t, test_projection_basis_longitudinal as l
from tests.unit import test_step_bound as b, test_riesz_persistence as riesz, test_dose_response as dose
from tests.unit.test_policy_point_exact import RiskRatioTilt
from count import fit, settings

def encode(x):
    if isinstance(x,np.ndarray):
        return (x.dtype.str,x.shape,x.tobytes() if not x.dtype.hasobject else encode(x.tolist()))
    if isinstance(x,float):
        return struct.pack('>d',x)
    if dc.is_dataclass(x):
        return (type(x).__name__,[(k.name,encode(getattr(x,k.name))) for k in dc.fields(x)])
    if isinstance(x,dict):
        return [(str(k),encode(v)) for k,v in x.items()]
    if isinstance(x,(list,tuple)):
        return [encode(a) for a in x]
    if callable(x):
        return type(x).__name__
    return x

def check(label,call):
    notes=[]
    warn=warnings.warn
    def collect(msg,*args,**kw):
        notes.append((str(msg),str(args[:1]),str(kw.get("category"))))
        return warn(msg,*args,**kw)
    warnings.warn=collect
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            obj=call()
        if hasattr(obj,'single') and not hasattr(obj,'estimates'):
            obj=obj.single()
        if hasattr(obj,'estimates'):
            record=({k:(e.psi,e.plugin_std_error,e.influence_curve,e.inference,e.support.label,e.ci if e.supplies_inference else None) for k,e in obj.estimates.items()},getattr(obj,'fluctuations',None),getattr(obj,'scores',None),getattr(obj,'msm_fits',None))
            status=[(k,str(getattr(e,'inference',None)),str(getattr(getattr(e,'support',None),'label',None))) for k,e in obj.estimates.items()]
        else:
            record=obj
            status=[obj.converged,obj.failure,obj.best_iterate]
        payload=repr(encode((record,notes)))
        import re
        payload=re.sub(r" object at 0x[0-9a-f]+>",">",payload)
        print(label,hashlib.sha256(payload.encode()).hexdigest(),len(notes),status,flush=True)
    except Exception as e:
        print(label,"ERROR",type(e).__name__,str(e)[:250])
    finally:
        warnings.warn=warn

for rule in ('relative','scaled_var','sample_size'):
    opts={} if rule=='relative' else dict(stopping=rule,stop=t.StopContext(None,1.))
    for mode in ('best','last'):
        check('raw-'+rule+mode,lambda:b.walk_solver(b.setting(8),8,iterate=mode,step_bound=.3,step_search=False,**opts))
        check('newton-'+rule+mode,lambda:t.newton(t.law(),iterate=mode,**opts))
        check('one-'+rule+mode,lambda:t.walk(t.law(),iterate=mode,**opts))
        check('hazard-'+rule+mode,lambda:l.fit(l.frame(n=120),iterate=mode,stopping=rule,**l.HAZARD))
    for bound in (.5,None):
        check('last-'+rule+str(bound),lambda:fit(937409101,rule,'last',bound=bound)[1])
check("oscillating",lambda:t.SOLVERS['fixed'](t.law(),iterate='best',max_iter=30))
check("unresolved",lambda:fit(837409165,**(settings(65,'external')|dict(max_iter=4)))[1])
check("plain",lambda:t.fit(t.frame(),iterate='best',step_bound=.05))
check("linear",lambda:t.fit(t.frame(),fluctuation="linear"))
check("policy",lambda:t.fit(t.frame(),policies=[RiskRatioTilt(1.2)],iterate='best',step_bound=.05))
check('dose',lambda:dose._fit(dose._sample(1200,3),dose.FIT_CURVE))
check('riesz',lambda:riesz._point('analytic'))
def sequential():
    return l.LTMLE({"treat":1,"control":0},n_folds=1,iterate="best",step_bound=.5,
        pseudo_learner=l.DummyRegressor(),outcome_learner=l.DummyClassifier(),
        treatment_learner=l.DummyClassifier(),censoring_learner=l.DummyClassifier()).fit(
        l.frame(),treatment="A",outcome=["Y1","Y2"],baseline=["W"],censoring=["C1","C2"],time_varying=[[],[]])
check("sequential",sequential)
