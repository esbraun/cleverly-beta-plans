"""Exercise the input options together on both sides of the policy comparison."""
from itertools import product
from pathlib import Path
from unittest.mock import patch
import warnings
import numpy as np
from sklearn.linear_model import LogisticRegression
import cleverly
from cleverly.longitudinal import estimator, LTMLE, DynamicRegimen, LongitudinalData
from cleverly.interventions import Incremental, DoseQuantile, Shift, FittedPolicy, JointPolicy
from cleverly.exceptions import CapabilityError
from cleverly.estimators.serialize import dumps, loads
from tests.unit import test_cluster_jackknife_fitted as j
from tests.unit import test_fitted_policy as f

assert Path(cleverly.__file__).resolve().parents[2]==Path.cwd()
warnings.simplefilter("ignore")
t,s=Incremental(2.),j.known_policy(1/3,2/3)
for cluster,weights,missing,pop in product((False,True),repeat=4):
    frame=j.tilt_frame()
    opts=dict(keep_learners=True,censoring_learner=LogisticRegression())
    cols=dict(f.TILT_COLUMNS,treatment_probabilities={"A1":f.HALF})
    if cluster:
        cols.update(id="id")
    if weights:
        frame["wt"]=1.+frame.id%3
        cols.update(weights="wt",mechanism_law="target")
    if pop:
        frame["A2"]=np.random.default_rng(42).normal(size=len(frame))
        frame["Y"]=frame.A1+frame.A2+frame.W+np.random.default_rng(8).normal(size=len(frame))
        cols.update(continuous_treatment=["A2"])
        opts.update(n_bootstrap=2,density_bins=10)
    if missing:
        rng=np.random.default_rng(5)
        frame["C1"]=rng.binomial(1,.95,len(frame))
        frame["C2"]=frame.C1*rng.binomial(1,.95,len(frame))
        frame["A2"]=frame.A2.where(frame.C1==1)
        frame["Y"]=frame.Y.where(frame.C2==1)
        cols.update(censoring=["C1","C2"])
    def nodes(tilt):
        last=Shift(.25,cap=DoseQuantile(.75),target="population") if pop else j.ARMS
        return j.scripted_regimens({"p":(t if tilt else s,last)})
    tag=" ".join(k for k,v in zip(("cluster","weights","missing","population"),(cluster,weights,missing,pop)) if v)
    print(tag or "independent",flush=True)
    with patch.object(estimator,"run_index_bootstrap",wraps=estimator.run_index_bootstrap) as fast:
        fit,oracle,_=j.tilt_pair(frame,nodes,columns=cols,**opts)
        assert not fast.called
    j.check_replay(fit,oracle)
    saved=loads(dumps(fit))
    if pop:
        for name in fit.estimates:
            x=saved.bootstrap.draws[name]
            assert len(x)==2 and np.isfinite(x).all()
            np.testing.assert_allclose(x,oracle.bootstrap.draws[name],rtol=1e-10,atol=1e-11)
    for law in (["absent","sample"] if weights else ["absent"]):
        bad=dict(cols)
        if law=="absent":
            bad.update(treatment_probabilities=None,mechanism_law=None)
        else:
            bad.update(mechanism_law="sample")
        data=LongitudinalData.from_frame(frame,**bad)
        for run in (saved.estimator.fit,saved.estimator.refit,saved.estimator._planned_fits,saved.estimator._preflight_policies):
            with patch("cleverly.longitudinal.regimen.fit_tuner",side_effect=AssertionError),patch("cleverly.longitudinal.regimen.fit_policy",side_effect=AssertionError):
                try:
                    run(data)
                except CapabilityError as error:
                    assert "Stochastic" in str(error) and "'A1'" in str(error) and "'A2'" in str(error)
                else:
                    raise AssertionError((tag,law,run))
    print("saved, replay, preflight, refusal and", "bootstrap" if pop else "fold average", "PASS")
print("16 combinations PASS")

