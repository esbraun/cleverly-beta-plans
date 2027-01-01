"""In-memory trial. Run check.py or sample.py with TRIAL=1."""
import inspect
import numpy as np
from cleverly.estimators import targeting as dr
from cleverly.riesz import direct,engine,longitudinal as panel

def edit(fn,*pairs):
    src=inspect.getsource(fn)
    for a,b in pairs:
        assert a in src,a
        src=src.replace(a,b)
    g=fn.__globals__
    exec("from __future__ import annotations\n"+src,g)
    return g[fn.__name__]

for name in ("solve_projection_once","solve_with_reduction","_solve_missing_outcome_reduction"):
    fn=getattr(dr,name)
    replacement=edit(fn,("_negligible_bar(data.n)","_negligible_bar(int(np.sum(data.weights>0)))"))
    fn.__code__=replacement.__code__

plan=edit(direct.plan_dictionaries,
          ("metadata_only: bool", "weights=None, metadata_only: bool"),
          ("[train for train","[train[weights[train]>0] for train"),
          ("np.ones(observed.shape[0], dtype=bool), continuous", "weights>0, continuous"))
fit=edit(direct.fit_point,("np.asarray(train, dtype","np.asarray(train[weights[train]>0], dtype"))
engine.fit_point=fit
from textwrap import dedent
for name in ("_nuisances","_point_memory_prediction","_plan_extras"):
    fn=getattr(engine.RieszTMLE,name)
    src=dedent(inspect.getsource(fn)).replace("strategy, metadata_only=True","strategy, weights=data.weights, metadata_only=True")
    g=dict(vars(engine),plan_dictionaries=plan)
    exec("from __future__ import annotations\nclass X:\n"+__import__("textwrap").indent(src,"    "),g)
    fn.__code__=getattr(g["X"],name).__code__
engine.plan_dictionaries=plan
edit(panel.plan_regimen_dictionaries,("masks.at_risk(time),","masks.at_risk(time) & (data.weights>0),"))
edit(panel._fit_stage,("moment_rows[train]","moment_rows[train] & (weights[train]>0)"))
from cleverly.fluctuation import mechanism as m
old=m.solve_bounded_mechanism
old.__code__=edit(old,("np.any((raw < lower) | (raw > upper))","np.any(((raw < lower) | (raw > upper)) & (w>0))")).__code__
from cleverly.fluctuation import _score as sc
from cleverly.estimators.drtmle import DRTMLE
context=DRTMLE._stop_context
def ctx(self,data,nuisance):
    s=context(self,data,nuisance)
    if s is not None and np.any(data.weights==0):
        object.__setattr__(s,"keep",data.weights>0)
    return s
DRTMLE._stop_context=ctx
def active(c,s):
    if not hasattr(s,"keep"):
        return sc.unit_influence(c,s.units)
    keep=s.keep
    return sc.unit_influence(c[keep]*(keep.sum()/len(c)),None if s.units is None else s.units[keep])
sc.active=active
for fn in (sc.rule_thresholds,sc.joint_rule_ratio):
    fn.__code__=edit(fn,("unit_influence(contributions, stop.units)","active(contributions,stop)")).__code__
