import sys, warnings
from unittest.mock import patch
import numpy as np
from cleverly.estimators.serialize import dumps, loads
from cleverly.longitudinal.estimator import _refit_bound, _fitted_replay_matches
from tests.unit import test_projection_basis_longitudinal as p
from tests.unit import test_replicate_weights_longitudinal as rw
from cleverly.longitudinal import hazard as h
warnings.simplefilter("ignore")
walk=h.walk_curve
cls=p.LTMLE

def direct(*a,**kw):
    state,f=walk(*a,**kw)
    _,g=walk(*a,**kw)
    assert (f.converged,f.failure,f.trace,getattr(f,"coding_bound",None))==(g.converged,g.failure,g.trace,getattr(g,"coding_bound",None))
    if hasattr(f,"coding_bound"): assert f.converged == (f.relative_score<=f.tol and f.coding_bound<=f.tol)
    calls.append(f.n_iter)
    return state,f

def factory(*args,**kwargs):
    global est
    kwargs["n_folds"]=3 if case=="split" else 1
    if case=="strata":
        for role in ("outcome","treatment","censoring"): kwargs[role+"_learner"]=rw.GLM(family="binomial")
    est=cls(*args,**kwargs)
    if case!="strata": return est
    class Prepared:
        def fit(self,data,**kw):
            data=data.copy()
            sample,design=rw._brr_frame(L=8,per=20)
            for col in (*design.columns,"wt","psu","st"):
                data[col]=sample[col]
            kw.update(id="psu",weights="wt",replicates=rw.ReplicateDesign(design.columns,"BRR",strata="st"))
            return est.fit(rw.LongitudinalData.from_frame(data,**kw))
    return Prepared()

d=p.frame(300,seed=[372889013,89,0,11,7])
d.W=(d.W>.7).astype(float)
miss=d.copy()
mask=(miss.index%6==0)&(miss.Y1==0)
miss.loc[mask,"C2"]=0
miss.loc[mask,"Y2"]=np.nan
cases=[
("reverse",d.iloc[::-1],{}),("zero",d.assign(wt=(d.index>9)*1.),{}),
("clusters",d.assign(c=d.index%40),dict(iterate="best")),
("flat",d.assign(Y1=0,Y2=0),{}),("limit",d,dict(g_bounds=(.6,1.))),
("split",d,dict(repeats=2,random_state=372889014)),
("pooled",d,dict(hazard_pooling="pooled")),("trim",d,dict(ratio_trim=.8)),
("empty",d.assign(Y1=np.where(d.A,0,d.Y1)),{}),("missing",miss,{}),
("causes",p.frame(300,causes=2),{}),
("bootstrap",d,dict(n_bootstrap=3,random_state=372891234)),
("strata",p.frame(320),dict(replicate_variance="refit"))]
for case,data,kw in cases:
    if len(sys.argv)>1 and case not in sys.argv: continue
    calls=[]
    with patch.object(h,"walk_curve",direct),patch.object(p,"LTMLE",factory):
        r=p.fit(data,**p.HAZARD,step_size=.02,**kw)
        first=len(calls)
        saved=loads(dumps(r))
        for draw,copy in zip(r.repeats,saved.repeats,strict=True):
            f=draw.msm_fits[0].hazard
            if hasattr(f,"coding_bound"): assert f.coding_bound==copy.msm_fits[0].hazard.coding_bound
            replay=_refit_bound(r,draw,r.config.g_bounds)
            assert f.trace==replay.msm_fits[0].hazard.trace
            if case=="strata": print("strata full replay",_fitted_replay_matches(r,draw,replay))
            else: assert _fitted_replay_matches(r,draw,replay)
        if case=="reverse":
            print("contrast",round(r.contrast(lambda x:x[0]-x[1],list(r.estimates)[-2:]).psi,6))
            assert est.refit(r.data).msm_fits[0].hazard.trace==f.trace
        if case in ("bootstrap","strata"): assert first>1
        print(case,first,calls,flush=True)
