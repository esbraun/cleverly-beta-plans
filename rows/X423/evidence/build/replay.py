"""Fresh positive masks after refit and second-path checks, no registered keys."""
import sys,warnings
import numpy as np
from tests.unit import test_drtmle_projection_once as p, test_drtmle_missing as m, test_riesz_direct as rd, test_stopping_rule_longitudinal as l, test_hazard_targeting_rules as hz
from tests.conftest import linear_in_sample,linear_drtmle,SELECTOR_CONFIGS
from cleverly.estimators import TMLE,DRTMLE,CTMLE
from cleverly.estimators.serialize import dumps,loads
from cleverly.fluctuation import _score
from cleverly.datasets import make_instrument
from cleverly.exceptions import CapabilityError
from cleverly import plotting
warnings.simplefilter("ignore")
def check(name):
    if name=="projection":
        f=p.sample(n=500)
        f["wt"]=np.where(np.arange(500)%7==0,0.,np.where(f.V>0,1.,2.))
        f["unit"]=np.arange(len(f))//5
        r=p.build(f,False,inputs={"weights":"wt","id":"unit"},n_bootstrap=2)
        assert all(e.bootstrap is not None for e in r.estimates.values())
        for fit in r,loads(dumps(r)):
            ret=fit.estimator.retarget(fit.data,fit.nuisance,estimands=("cate_projection",))[0]
            np.testing.assert_allclose([e.psi for e in ret.values()],p.point(r),atol=1e-10)
            assert len(fit.diagnostics.truncation_curve(bounds=[.01,.02]).to_frame())==6
    elif name.startswith("replicate"):
        from tests.unit import test_replicate_weights as rw, test_replicate_weights_longitudinal as rl
        from cleverly.learners import GLM
        active=_score.StopContext.active
        counts=set()
        def track(self,c):
            counts.add(len(c) if self.positive is None else int(self.positive.sum()))
            return active(self,c)
        _score.StopContext.active=track
        try:
            if name=="replicate":
                frame,design=rl._jk1_frame(J=7,per=40)
                data=rl.LongitudinalData.from_frame(frame,replicates=design,**rl.KW)
                r=rl._fit(rl._glm_ltmle(replicate_variance="refit",stopping="sample_size"),data)
                assert next(iter(r.values())).replicate.route=="refit"
                assert counts=={240,280},counts
            else:
                data=rw._data(rw._point_frame(J=16),replicates=rw._jk1_design(16))
                est=TMLE(outcome_learner=GLM(family="binomial"),treatment_learner=GLM(family="binomial"),
                    cross_fit=False,random_state=0,replicate_variance="refit",estimands=["ate"],stopping="sample_size")
                r=est.fit(data).single()
                assert r.estimates["ate"].replicate.route=="refit"
                assert counts=={450,480},counts
            print("JK1 sizes",counts)
        finally:_score.StopContext.active=active
    elif name.startswith("MAR"):
        k=int(name[-1])
        f=m._with_arms(m._trial(600),k)
        f["wt"]=np.where(np.arange(len(f))%7,1.2,0.)
        f["unit"]=np.arange(len(f))//3
        r=m._estimator(estimands=("ate",),stopping="sample_size").fit(f,outcome="Y",treatment="A",covariates=["W1","W2"],delta="Delta",weights="wt",id="unit").single()
        np.testing.assert_allclose(r.fluctuations["mean"].thresholds,1/200)
        z=loads(dumps(r))
        assert all(z.estimates[k].psi==e.psi for k,e in r.estimates.items())
    elif name=="riesz":
        f=rd._arm_law(600,17)[0]
        f["wt"]=np.where(np.arange(len(f))%7,1.2,-0.)
        f["unit"]=np.arange(len(f))//3
        r=rd._fit(f,design={"weights":"wt","cluster":"unit"},representer=rd.DirectRiesz(penalty=.75),n_folds=3)
        z=loads(dumps(r))
        for s in z.stacks[0]:
            np.testing.assert_array_equal(s.direct.evaluate(s.level),s.alpha)
            np.testing.assert_array_equal(s.direct.evaluate(s.level,s.level),s.alpha_star)
        assert not z.diagnostics.nuisance_models().representer_frame().empty
        try:plotting.overlap(z)
        except CapabilityError as e:assert e.refusal==rd.DIRECT_NO_PROPENSITY
        else:raise AssertionError
        target=z.estimator.retarget(z.data,z.nuisance,estimands=("ate",))[0]
        assert target["ate"].psi==z.estimates["ate"].psi
    elif name in ("sequential","msm","hazard"):
        if name=="hazard":
            frame=hz.LAW.frame()
            est=l.LTMLE(hz.REGIMENS,n_folds=1,survival_model="hazard",stopping="scaled_var",outcome_learner=hz.ArmOnly(),treatment_learner=hz.CellProbabilities(),censoring_learner=hz.CellMeans())
            cols=hz.LAW.fit_columns()
        else:
            frame=l.msm_module.panel(120) if name=="msm" else l.make_longitudinal(n=300,seed=12)[0]
            cols=dict(outcome="Y",**l.NODES)
            if name=="msm":cols.update(time_varying=(("L1",),("L2",)))
            est=l.LTMLE(l.PLANS,n_folds=1,stopping="scaled_var",msm=l.msm_module.DOSE if name=="msm" else None,**l.learners())
        frame["wt"]=np.where(np.arange(len(frame))%11,1.1,0.)
        frame["unit"]=np.arange(len(frame))//2
        r=est.fit(frame,weights="wt",id="unit",**cols)
        z=loads(dumps(r))
        refit=est.refit(r.data)
        for k,e in r.estimates.items():
            np.testing.assert_array_equal(e.influence_curve,z.estimates[k].influence_curve)
            np.testing.assert_array_equal(e.influence_curve,refit.estimates[k].influence_curve)
    else:
        f=make_instrument(n=500,seed=44)[0]
        f["wt"]=np.where(np.arange(len(f))//5%8,1.1,-0.)
        f["unit"]=np.arange(len(f))//5
        opts=dict(stopping="sample_size",estimands=("ate",))
        if name=="ctmle":est=CTMLE(strategy="ordered",**linear_in_sample(**opts),**SELECTOR_CONFIGS["ordered"])
        elif name=="ordinary":est=TMLE(**linear_in_sample(**opts))
        else:
            if name=="bootstrap":opts.update(stopping="relative",n_bootstrap=2)
            est=DRTMLE(**linear_drtmle(cross_fit=False,**opts))
        r=est.fit(f,outcome="Y",treatment="A",weights="wt",**({} if name=="ctmle" else {"id":"unit"})).single()
        z=loads(dumps(r))
        if name=="bootstrap":assert z.estimates["ate"].bootstrap is not None
        else:np.testing.assert_allclose(z.fluctuations["mean"].thresholds,1/(435 if name=="ctmle" else 87))
        a,b=z.estimator.retarget(z.data,z.nuisance,estimands=("ate",))
        np.testing.assert_allclose(a["ate"].psi,r.estimates["ate"].psi,atol=1e-10)
for case in sys.argv[1:] or "ordinary dr ctmle bootstrap projection MAR2 MAR3 riesz sequential msm hazard replicate replicatePoint".split():
    check(case)
    print(case,"OK",flush=True)
