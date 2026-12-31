"""Secondary fits outside the focused examples. Run from tmle."""
import warnings
from pathlib import Path
from unittest.mock import patch

import numpy as np
from sklearn.linear_model import LinearRegression, LogisticRegression
import cleverly
from cleverly.estimators.serialize import dumps, loads
from cleverly.exceptions import CapabilityError
from cleverly.interventions import Incremental
from cleverly.longitudinal import LTMLE, LongitudinalData, SequentialGComputation, SequentialIPW, SDR, IPSI
from cleverly.longitudinal import estimator
from tests.unit import test_cluster_jackknife_fitted as j
from tests.unit import test_replicate_weights_longitudinal as rw

assert Path(cleverly.__file__).resolve().parents[2] == Path.cwd()
warnings.simplefilter("ignore")
cols = dict(outcome="Y",baseline=["W"],treatment=["A1","A2"],
            treatment_probabilities={a:{0:"P",1:"P"} for a in ("A1","A2")})
opts = dict(**j.CONTINUOUS, treatment_learner=LogisticRegression(),random_state=0,n_folds=5,simultaneous=False)
t, s = Incremental(2.), j.known_policy(1/3,2/3)
frame = j.tilt_frame()


def mixed(node):
    return j.scripted_regimens({"p":(node,j.ARMS)})


for engine in (SequentialIPW,SequentialGComputation,SDR,IPSI):
    for node in (t,s):
        settings = dict(random_state=0,n_folds=5)
        if engine is not SequentialIPW:
            settings.update(j.CONTINUOUS)
        if engine in (SDR,IPSI):
            settings.update(treatment_learner=LogisticRegression())
        try:
            report=engine(mixed(node),**settings).fit(frame,**cols)
        except (ValueError,CapabilityError) as exc:
            print(engine.__name__,type(node).__name__,type(exc).__name__,str(exc)[:120])
        else:
            print(engine.__name__,type(node).__name__,next(iter(report.estimates.values())).psi)

draws=[]
for node in (t,s):
    with patch.object(estimator,"run_index_bootstrap",wraps=estimator.run_index_bootstrap) as fast:
        report=LTMLE({"p":(node,1)},**(opts|dict(n_folds=1,n_bootstrap=2))).fit(frame,**cols)
        print("tilt-only control fast bootstrap",fast.call_count)
        draws.append(report.bootstrap.draws)
for key in draws[0]:
    np.testing.assert_allclose(draws[0][key],draws[1][key],rtol=1e-10,atol=1e-11)
print("bootstrap control equal")
rf,design=rw._jk1_frame(J=20,per=20)
rf["P"]=0.5
data=LongitudinalData.from_frame(rf,replicates=design,**rw.KW,mechanism_law="target",treatment_probabilities={"a1":{0:"P",1:"P"}})
fits=[]
for node in (t,s):
    options=opts|dict(q_bounds=None,outcome_learner=LogisticRegression())
    model=LTMLE(mixed(node),**options)
    fit=model.fit(data)
    fits.append(fit)
    try:
        LTMLE(mixed(node),replicate_variance="refit",**options).fit(data)
    except CapabilityError as exc:
        print("replicate refit refused",str(exc)[:160])
    else:
        raise AssertionError("cross-fit replicate refit admitted")
j.check_reports(*fits)
j.check_replay(*fits)
print("linearized replicate fit, save and replay equal")

