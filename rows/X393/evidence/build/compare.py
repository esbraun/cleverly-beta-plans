"""From either library tree, use the same inputs and compare in execution order."""
import dataclasses
import hashlib
import importlib.util
import json
import struct
import warnings
from collections.abc import Mapping
from pathlib import Path
from unittest.mock import patch

import numpy as np
import pytest
from tests.unit import test_bootstrap_fast_path as fast

spec = importlib.util.spec_from_file_location("fixtures", "../tmle/tests/unit/test_longitudinal_bound_refit_warning.py")
f = importlib.util.module_from_spec(spec)
spec.loader.exec_module(f)
warnings.simplefilter("ignore")
base = Path.cwd().name == "base"
folder = Path(__file__).parent
reference = folder / "base.jsonl"
expected = [] if base else [json.loads(line) for line in reference.read_text().splitlines()]
rows = []

def pack(x):
    if isinstance(x, np.ndarray):
        return [str(x.dtype),x.shape,pack(x.tolist()) if x.dtype.hasobject else x.tobytes().hex()]
    if isinstance(x, np.generic):
        return [str(x.dtype),x.tobytes().hex()]
    if isinstance(x, float):
        return struct.pack(">d", x).hex()
    if isinstance(x, (int,str,type(None),bool)):
        return x
    if isinstance(x, type):
        return [x.__module__,x.__qualname__]
    if dataclasses.is_dataclass(x):
        return [type(x).__name__,[(a.name,pack(getattr(x,a.name))) for a in dataclasses.fields(x)]]
    if isinstance(x,Mapping):
        return [(pack(k),pack(v)) for k,v in x.items()]
    if isinstance(x,(set,frozenset)):
        return pack(sorted(x))
    if isinstance(x,(tuple,list)):
        return [pack(v) for v in x]
    raise TypeError(type(x))

def digest(x):
    return hashlib.sha256(json.dumps(pack(x),allow_nan=False).encode()).hexdigest()

def record(name,x,extra=()):
    estimates = list(x.estimates.values())
    new = f.alerts(x) if not base else []
    previous = [w for w in x.fit_warnings if w not in new]
    answers = [(e.name,e.psi,e.inference,e.support.label,
                (e.std_error,e.ci) if e.supplies_inference else None) for e in estimates]
    row = dict(case=name,answers=digest(answers),estimates=digest(x.estimates),
        failures=digest([(e.jackknife,e.replicate) for e in estimates]),
        warnings=digest(previous),prior=len(previous),convergence=digest(x.converged),
        band=digest(x.simultaneous),extra=digest(extra))
    if not base:
        assert expected[len(rows)] == row, (name,expected[len(rows)],row)
    rows.append(row)
    print(name,len(answers),len(previous),len(new),row["answers"][:12],flush=True)

def fit(name,est,data,*,saved=False,derive=False):
    x=est.fit(data)
    extra=()
    if derive:
        names=list(x)[:2]
        extra=(x.contrast(lambda v:v[1]-v[0],names),x.ratio(*names))
    record(name,x,extra)
    if saved:
        y=f.loads(f.dumps(x))
        record(name+"-loaded",y)
        record(name+"-saved-refit",y.estimator.refit(y.data))
    return x

frame,_=f.sample()
data=f.data(frame)
fit("mean",f.model(),data,saved=True,derive=True)
record("study",f.study_fit(frame,1))
with f.parallel_config(backend="threading"):
    fit("threads",f.model(n_jobs=2),data)
    record("study-threads",f.study_fit(frame,2))
for label,b in [("absent",None),("empty",{}),("range",{1:(0.,1.)}),("tiny",{1:(1e-12,1.)}),("loose",{1:(.001,.99)})]:
    fit(label,f.model(node_bounds=b),data)
for b in (None,{1:(.001,.999)}):
    fit("cap-"+str(bool(b)),f.model(node_bounds=b,step_bound=1e-5,max_iter=1),data)
fit("upper",f.model(node_bounds={1:(0.,.97)}),f.data(frame.assign(y=1-frame.y)))
fit("units",f.model(node_bounds={1:(10.6,30.)},q_bounds=(10.,30.)),f.data(frame.assign(y=10.+20.*frame.y)))
for arms in [f.ONE,f.BOTH]:
    fit("hazard"+str(len(arms)),*f.hazard(regimens=arms),saved=True)
fit("one-step",*f.hazard(targeting="one_step",max_iter=2))
for iso in [True,False]:
    est,d=f.pool(iso)
    x=est.fit(d)
    record("pool"+str(iso),x,(x.rmst("one",2),x.contrast(lambda v:v[1]-v[0],list(x))))
fit("fold-policy",f.policy()[0],f.data(f.sample(39310,240,.1)[0]))
grouped=f.data(frame.assign(g=np.arange(96)//6))
x=fit("folds",f.model(n_folds=5),grouped)
draw=x.repeats[0]
record("frozen",x.estimator.refit(grouped,frozen_folds=(draw.folds,),frozen_seeds=(draw.seed,)))
for label,df in [("zero",frame.assign(wt=(frame.g!=7).astype(float))),
                 ("constant",frame.assign(y=0,wt=1.)),
                 ("separated",frame.assign(y=frame.y*(1-frame.a),wt=1.)),
                 ("lost",frame.assign(a=frame.a*(frame.g==1),wt=1.))]:
    fit(label,f.model(),f.data(df,weights="wt"))
for mse in [True,False]:
    for scale in [None,0.,1.]:
        est,d=f.replicate(scale,mse)
        x=fit(f"rep-{mse}-{scale}",est,d,saved=scale==1.)
        if scale:
            band=f.simultaneous_bands(x.estimates,n_replicates=40000,random_state=0,band_reference="t")
            record("band-"+str(mse),x,band)
fit("no follower",*f.replicate(lost=True))
fit("linearized",*f.replicate(replicate_variance="linearized"))
for route,est,d in [("jack",f.model(),data),("rep",*f.replicate())]:
    with patch.object(f.LTMLE,"refit",side_effect=ValueError("injected")):
        fit("raised-"+route,est,d)

for missing in [False,True]:
    for weighted in [False,True]:
        df=frame.assign(wt=1.+frame.g/100,obs=(frame.index%12!=0).astype(int))
        if missing:
            df["y"]=df.y.where(df.obs==1)
        prepared=f.data(df,weights="wt" if weighted else None,censoring=["obs"] if missing else None)
        tag=f"missing-{missing}-weights-{weighted}"
        fit(tag,f.model(censoring_learner=f.LogisticRegression()),prepared,saved=True)
        ic=fit(tag+"-ic",f.model(cluster_variance="influence_curve",censoring_learner=f.LogisticRegression()),prepared)
        curve=f.module.longitudinal_truncation_curve(ic,[.01])
        record(tag+"-replay",ic,curve.to_numpy())
for missing in (False,True):
    df,_=f.sample(408,144,.07)
    df["wt"]=1.+df.g/100
    df["stratum"]=df.g//6
    df["obs"]=(df.index%12!=0).astype(int)
    if missing:
        df["y"]=df.y.where(df.obs==1)
    cols=tuple("r"+str(k) for k in range(12))
    for k,c in enumerate(cols):
        df[c]=df.wt*(df.g!=k)*12/11
    df["extra"]=df.wt*2*(df.index<72)
    design=f.ReplicateDesign((*cols,"extra"),"other",scale=11/12,rscales=(1.,)*13,degf=11,mse=True,strata="stratum")
    d=f.data(df,weights="wt",replicates=design,censoring=["obs"] if missing else None)
    est=f.model(regimens=f.ONE,cluster_variance="influence_curve",replicate_variance="refit",censoring_learner=f.LogisticRegression())
    fit("stratified-"+str(missing),est,d,saved=True)
fast_fit=fast._fit(pytest.MonkeyPatch(),"LTMLE",2)
assert fast_fit.replicate is not None
record("fast",fast_fit.result,fast_fit.result.bootstrap)
assert base or len(expected)==len(rows)
with (folder / ("base.jsonl" if base else "build.jsonl")).open("w",newline="\n") as out:
    for row in rows:
        print(json.dumps(row),file=out)
print(len(rows),"reference" if base else "bit-identical")

