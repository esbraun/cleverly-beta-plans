from check import run,draw,_iptw,warnings
from cleverly.estimators.serialize import dumps,loads
from tests.unit.test_adaptive_iptw_repeats import _draw_estimates
warnings.simplefilter("ignore")
import numpy as np
from tests.unit.test_adaptive_iptw_refute import _refute
from tests.unit._capability_sweep_support import _missing_frame
import traceback
failed=[]
for kind in ("reverse","zero","fold","cluster","constant","all","rare","bound","cap","strata","weights","missing"):
    out=[]
    for c in (1.,1e-4,1e6):
        d,p=draw(0,600,.5)
        j=np.arange(600)
        opts=dict(estimands=("ate",),random_state=1)
        kw=dict(covariates=["W1","W2"])
        if kind=="weights": d["wt"]=1+j%4; kw.update(weights="wt",mechanism_law="target")
        if kind=="missing": d=_missing_frame(); j=np.arange(len(d)); kw.update(delta="Delta")
        if kind=="reverse" and c!=1: j=j[::-1]
        if kind=="zero":
            if c==1: j=j[30:]
            else:
                d["wt"]=(j>=30).astype(float)
                kw.update(weights="wt",mechanism_law="target")
        if kind=="fold": opts.update(cross_fit=True,n_folds=3,repeats=3)
        if kind=="cluster": d["cl"]=j//3; kw.update(id="cl")
        if kind=="strata": d["S"]=j%2; kw.update(strata=["S"],covariates=["W1","W2","S"])
        if kind=="constant": d.loc[d.A==1,"Y"]=0
        if kind=="all": d.Y=2.
        if kind=="rare": d.A=(j<12).astype(int); p[:]=.025; opts.update(g_bounds=(.001,.999))
        if kind=="bound": p=np.clip(p,.35,.65); opts.update(g_bounds=(.35,.65))
        if kind=="cap": opts.update(max_iter=1)
        try:
            f=_iptw(**opts).fit(d.assign(Y=d.Y*c).iloc[j].reset_index(drop=True),
                treatment="A",outcome="Y",**({} if kind=="missing" else dict(treatment_probabilities=np.c_[1-p,p][j])),**kw).single()
            e=f.estimates["ate"]
            r=f.extra["adaptive_iptw"]
            assert loads(dumps(f)).estimates["ate"].psi==e.psi
            if kind in ("reverse","weights","cluster","strata","missing"): assert f.estimator.refit(f.data).estimates["ate"].psi==e.psi
            if kind=="fold":
                for z,v in zip(f.repeats,_draw_estimates(f),strict=True):
                    assert v["ate"].psi==z.psi["ate"]
            if kind in ("weights","zero","cluster","strata","missing","reverse"):
                cached,_=f.estimator.retarget(f.data,f.nuisance,estimands=tuple(f.config.estimands),g_bounds=f.config.g_bounds)
                assert cached["ate"].psi==e.psi
            if c==1e-4 and kind in ("weights","cluster","strata","missing","fold","reverse"):
                b=_refute(f,"bootstrap_stability",n_replicates=3,random_state=42901)
                assert len(b.values)==3
            out.append((e.psi/c,r.stop,r.rounds,e.inference,sum(r.bound_active.values())))
        except Exception as ex: failed.append(kind); traceback.print_exc()
    print(kind,out)
    if len(out)==3:
        assert np.ptp([x[0] for x in out]) < 1e-8
        assert len({(x[1],x[3]) for x in out})==1
assert not failed,failed
