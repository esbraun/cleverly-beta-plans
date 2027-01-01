"""Run from either tree with its own import path. Compare the emitted lines bytewise."""
import copy, hashlib, struct, warnings, sys
from collections.abc import Mapping
from dataclasses import fields, is_dataclass
from pathlib import Path
import numpy as np
import pandas as pd
from tests.unit import test_few_folds as t
from cleverly.estimators.serialize import dumps, loads, save, load
from cleverly.exposure_ranking import _map_designs
from cleverly.longitudinal.estimator import longitudinal_truncation_curve
from cleverly.inference import Transform

def encode(x):
    if type(x).__name__=="UnitVariances":return encode(vars(x))
    if isinstance(x,np.ndarray):
        return (x.dtype.str,x.shape,encode(x.tolist()) if x.dtype.hasobject else x.tobytes())
    if isinstance(x,(float,np.floating)):
        return struct.pack(">d",x)
    if isinstance(x,Mapping):
        return tuple((k,encode(v)) for k,v in x.items())
    if isinstance(x,(tuple,list)):
        return tuple(map(encode,x))
    if is_dataclass(x):
        return (type(x).__name__,[(f.name,encode(getattr(x,f.name))) for f in fields(x)])
    if callable(x):
        return getattr(x,"__qualname__",type(x).__name__)
    return str(x)

def digest(x):
    return hashlib.sha256(repr(encode(x)).encode()).hexdigest()

def structural():
    rng=np.random.default_rng(0)
    n=2000
    w=rng.normal(size=n)
    a=rng.binomial(1,.5,n)
    l=w+a+rng.normal(size=n)
    b=rng.binomial(1,.5,n)
    frame=pd.DataFrame(dict(W=w,A1=a,L2=l,A2=b,Y=l+b+rng.normal(size=n)))
    return t.StructuralNestedMean({"always":1,"never":0},reference="never",outcome_learner=t.GLM(),treatment_learner=t.GLM(),random_state=0,n_folds=2,repeats=11).fit(frame,**t._columns(t.LTMLE))

def point(**opts):
    config=dict(estimands=("ey1","ey0","rr","or","ate"),outcome_learner=t.GLM(),treatment_learner=t.GLM(),random_state=0,simultaneous=False,n_folds=5,repeats=3)
    config.update(opts)
    return t.TMLE(**config).fit(t._frame(),**t._columns(t.TMLE)).single()

def cases():
    from tests.unit import test_riesz_persistence as riesz, test_longitudinal_repeats as lng
    from tests.unit import test_two_phase as two, test_learned_rule_arms as rule
    from tests.unit import test_cde_projection as cde
    for kind in t.ESTIMATORS:
        for k in (2,5):
            yield kind.__name__+str(k),lambda:t._fit(kind,n_folds=k,repeats=3)
    yield "point",point
    yield "kept",lambda:point(keep_learners=True)
    yield "ranking",lambda:_map_designs(point(),lambda data,i:copy.copy(data))
    yield "cv",lambda:point(estimands=("ey1","ey0","ate"),cv_evaluation=True,targeting_scheme="fold")
    yield "rule",lambda:rule.fit(cv_evaluation=False,repeats=3)
    yield "riesz",lambda:riesz._point("repeats")
    yield "two",lambda:two._glm_fit(False)
    yield "structural",structural
    yield "survival",lambda:lng._fit("survival",repeats=4)
    for k in (2,5):
        yield "node"+str(k),lambda:t.BlipProjection(outcome_learner=t.GLM(),treatment_learner=t.GLM(),n_folds=k,random_state=0).fit(t._frame(),**t._columns(t.LTMLE))
    def projection():
        frame=pd.concat([cde.law.frame(complete=True)]*6,ignore_index=True)
        spec=cde.effect(0,frame=frame,missing=False)
        return spec.estimate(**{key+"_learner":cde.LogisticRegression(max_iter=2000) for key in ["outcome","treatment","intermediate"]},cross_fit=True,n_folds=3,repeats=3,random_state=4)
    yield "projection",projection
    def refit():
        fit=point()
        d=fit.repeats
        result=fit.estimator.refit(fit.data,frozen_folds=tuple(x.folds for x in d),frozen_seeds=tuple(x.seed for x in d))
        return result.single() if hasattr(result,"single") else result
    yield "frozen",refit
    yield "sliced",lambda:t._estimator(t.LTMLE,n_folds=5).refit(t._fit(t.LTMLE,n_folds=5).data,frozen_folds=t._FitSplits((t.random_partition(240,2,seed=1),)),frozen_seeds=(1,))

def snapshot(tag,r):
    from cleverly._summary.vocabulary import BLIP_NODE_FITS
    summary=str(r.summary())
    if tag.startswith("node"):
        summary=" ".join(summary.split()).replace(BLIP_NODE_FITS,"<node guidance>")
    out=[r.estimates,summary,getattr(r,"simultaneous",None),getattr(r,"bootstrap",None)]
    if getattr(r,"n_repeats",0)>1:
        out.append(dict(r.repeat_spread()))
    if tag in ("point","structural","survival","ranking","frozen"):
        out.append(r.covariance(list(r.estimates)))
    if tag=="point":
        out.extend([r.ratio("ey1","ey0"),r.contrast(lambda p:p[0]-p[1],("ey1","ey0")),r.contrast(lambda p:p[0]/p[1],("ey1","ey0"),transform=Transform.log())])
    if tag=="survival":out.append(r.rmst("always",3,versus="never"))
    if tag=="LTMLE5":out.append(longitudinal_truncation_curve(r,[.01,.05]))
    if tag=="projection":out.append(r.effect_curve().model.draws)
    return digest(out)

def check(tag,build):
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        r=build()
        before=snapshot(tag,r)
        if hasattr(r,"_repeats") and len(r._repeats)>1:
            for draw in r.repeats:
                for name in ("estimates","diagnostics","psi"):
                    if isinstance(getattr(draw,name,None),dict):getattr(draw,name).clear()
        if hasattr(r,"_node_fits") and tag=="node2":
            for node in r.node_fits:node.estimates.clear()
        after=snapshot(tag,r)
        memory=snapshot(tag,loads(dumps(r)))
        disk=snapshot(tag,load(save(r,Path(sys.argv[1])/(tag+".pkl"))))
        assert before==after==memory==disk,(before,after,memory,disk)
        print(tag,before,digest([(w.category.__name__,str(w.message)) for w in caught]),flush=True)

if __name__=="__main__":
    for tag,build in cases():
        if len(sys.argv)>2 and tag not in sys.argv[2:]:continue
        try:check(tag,build)
        except Exception as e:print(tag,type(e).__name__,str(e)[:350],flush=True)
