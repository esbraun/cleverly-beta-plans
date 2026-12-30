"""Run in base, then tmle. Compare all original estimate fields and the curves as bytes."""
from pathlib import Path
from dataclasses import fields,is_dataclass,replace
import hashlib,sys,struct,json,warnings
import numpy as np
import cleverly
from cleverly.inference import influence as inf
from cleverly.longitudinal.estimator import _refit_bound
from cleverly.estimators.serialize import dumps,loads
from tests.unit.test_measured_targets import _fit
from tests.studies import canonical_hazard_time_varying_multinode as h
from tests.unit.test_ipsi_e2e import IPSI,TILTS,LONGITUDINAL_NODES,longitudinal_learners,make_longitudinal
warnings.simplefilter("ignore")
here=Path.cwd()
out=Path(__file__).parent
assert Path(cleverly.__file__).resolve()==here/"src/cleverly/__init__.py"
print(here.name,"src/cleverly/__init__.py")
base=here.name=="base"
data={}
reference={} if base else json.loads((out/"base.json").read_text())
def freeze(x,strict=False):
    if is_dataclass(x):
        return (type(x).__qualname__,[(f.name,freeze(getattr(x,f.name),strict)) for f in fields(x)
            if (strict or f.name not in ("held","_inherited_flag","_before_flag","_hidden"))])
    if isinstance(x,np.ndarray):
        if x.dtype.hasobject:return freeze(x.tolist(),strict)
        return (x.shape,str(x.dtype),hashlib.sha256(x.tobytes()).hexdigest())
    if isinstance(x,float):return struct.pack(">d",x).hex()
    if isinstance(x,dict):return [(k,freeze(v,strict)) for k,v in x.items()]
    if isinstance(x,(tuple,list)):return [freeze(v,strict) for v in x]
    if callable(x):return x.__qualname__
    return repr(x)
def digest(x,strict=False):
    return hashlib.sha256(repr(freeze(x,strict)).encode()).hexdigest()
def record(case,estimates):
    diff=0
    for name,e in estimates.items():
        key=case+"/"+name
        decisions=len(e.components[0]._record.population.nodes) if e.components and e.components[0]._record else 0
        if case.startswith(("G49","G63.held")):decisions=1
        bare=e
        if base and decisions>1 and e._added:
            bare=replace(e)
            object.__setattr__(bare,"_added",0.)
        def all_fields(item):
            return digest((item,item.ci if item.supplies_inference else None,item.to_dict()))
        row=dict(point=digest(e.psi),curve=digest(e.influence_curve),full=all_fields(e),bare=all_fields(bare))
        data[key]=row
        if base:continue
        ref=reference[key]
        assert (row["point"],row["curve"])==(ref["point"],ref["curve"]),key
        if e._hidden and e._added==0:
            diff+=1
            fn=inf.hidden_variance
            try:
                inf.hidden_variance=lambda *_:0.
                zero=replace(e)
            finally:inf.hidden_variance=fn
            assert zero._hidden==0 and all(digest(getattr(e,f.name),True)==digest(getattr(zero,f.name),True)
                for f in fields(e) if f.name!="_hidden"),key
            assert row["full"]==ref["bare"],key
        elif not getattr(e,"_flag","") and not case.startswith("split"):
            assert row["full"]==ref["full"],key
    print(case,len(estimates),"unflagged positive T",diff)
for name in ["G49.in_sample","G63.held.cross_fitted","G31.survival"]:
    record(name,_fit(name).estimates)
for seed in [73103,73192]:
    d,_=h.draw_from_seed("multinode",2000,seed)
    fit=h.fit("multinode",d,simultaneous=True)
    record(str(seed),fit.estimates)
    if seed==73103:
        r=h.LTMLE(h.regimens(),reference=h.REFERENCE,n_folds=2,repeats=2,simultaneous=False,
            survival_model="hazard",targeting=h.ALGORITHM,tol=h.TOL,random_state=0,**h.learners()).fit(d,**h.law.LAW.columns())
        record("median",r.estimates)
        for i,draw in enumerate(r.repeats):record("split"+str(i),draw.estimates)
        if not base:
            for label in ["policy","rule"]:
                k=h.contrast_name(label,3)
                print(k,[part.estimates[k]._hidden_factor for part in r.repeats],r[k].psi,r[k].ci,r[k]._flag,r[k]._added)
                double=r.contrast(lambda x:2*x[0],[k],name="double")
                print("double",double.psi,double._flag)
for n in (400,800):
    d,_=make_longitudinal(n=n,seed=0)
    r=IPSI(TILTS,**longitudinal_learners()).fit(d,outcome="Y",**LONGITUDINAL_NODES)
    record("ipsi"+str(n),r.estimates)
    for b in [r.config.g_bounds,(.05,1.)]:
        record(str((n,b)),_refit_bound(r,r.repeats[0],b).estimates)
if not base:assert data.keys()==reference.keys()
(out/(here.name+".json")).write_text(json.dumps(data,sort_keys=True,indent=1)+"\n",newline="\n")
print("estimates",len(data))
