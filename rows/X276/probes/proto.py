import sys, warnings
sys.path[:0]=['/home/user/cleverly-tmle','/tmp/x276']
from probe import *
from cleverly.longitudinal import drift
import cleverly._support as SU
import tests.studies.survival_dr_tmle as S
C=drift.SurvivalDRTMLE
patched=sys.argv[2]=="1"
def declared(d):
    k=d.known_mechanisms
    return k is not None and k.treatment[0] is not None and all(v is not None for v in list(k.censoring)[1:])
if patched:
    orig=SU.longitudinal_key; cur={}
    def key(est,data,**kw):
        if isinstance(est,C) and not est.guard and not declared(data):
            est._support_engine=("tmle",)
            try: return orig(est,data,**kw)
            finally: del est._support_engine
        return orig(est,data,**kw)
    SU.longitudinal_key=key
    tm=C._truncation_mode
    C._truncation_mode=lambda s: tm(s) if s.guard else ("auto" if isinstance(s.g_bounds,str) else "fixed")
    br=C._boundary_reach
    def reach(s,data,plans,**k):
        if s.guard or declared(data): return "drift"
        s._boundary_kind=None
        try: return br(s,data,plans,**k)
        finally: del s._boundary_kind
    C._boundary_reach=reach
def row(r):
    if isinstance(r,Exception): return [("RAISED",type(r).__name__,str(r)[:90])]
    out=[]
    for k,e in r.estimates.items():
        try: ci=tuple(round(x,8) for x in e.ci)
        except Exception: ci="withheld"
        out.append((k,round(e.psi,10),ci,e.inference,e.support.label,e.support.row))
    return out
def one(f):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        try: return row(f())
        except Exception as e: return row(e)
def tri(tag,d,arms=ARMS,**kw):
    b=dict(reference="a0",outcome_learner=T.glm(),treatment_learner=T.glm(),censoring_learner=T.glm(),n_folds=2,random_state=0,horizons=[5.0],max_iter=200)|kw
    n=one(lambda:LTMLE(arms,survival_model="hazard",simultaneous=False,**b).fit(d))
    e=one(lambda:C(arms,guard=(),**b).fit(d))
    c=one(lambda:C(arms,**b).fit(d))
    print(f"== {tag}: empty equals native (values+status+label): {n==e}")
    for nm,x in (("native",n),("empty",e),("default",c)):
        for t in x: print("  ",nm,*t)
case=sys.argv[1]
import numpy as np
if case=="declared":
    f=S.law.sample(1000,90432,trial=True); d=S.container(f,treatment=True,censoring=True); s=S.settings("known"); s["max_iter"]=200
    tri("declared",d,S.law.ARMS,**s)
    tri("declared truncated",d,S.law.ARMS,**(s|dict(g_bounds=(0.4,1.0))))
if case=="trunc": tri("truncated",T.container(sample_frame(1000,3)),g_bounds=(0.45,1.0))
if case=="boundary":
    f=sample_frame(1000,4); f=f[~((f.time==1)&(f.event==1))].reset_index(drop=True); tri("constant node",T.container(f))
if case=="insample":
    tri("in sample",T.container(sample_frame(1000,5)),n_folds=1)
    f=sample_frame(1200,6); f["id"]=np.repeat(np.arange(60),20); tri("clustered in sample",T.container(f,id="id"),n_folds=1)
if case=="treatonly":
    f=sample_frame(1000,8,known=True)
    f2=S.law.sample(1000,8,trial=True); tri("treatment declared only",S.container(f2,treatment=True,censoring=False),S.law.ARMS,n_folds=10)
