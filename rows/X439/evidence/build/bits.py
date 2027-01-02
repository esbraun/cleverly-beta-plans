"""Run separately with each checkout on PYTHONPATH and PYTHONHASHSEED=0."""
from hashlib import sha256
import warnings
import numpy as np
from cleverly.longitudinal import ParametricGFormula, DynamicRegimen
from tests.unit.test_unseen_history_share import TWO_LEVELS,table,HALF,Incremental

frame=table({**TWO_LEVELS,(0,1):100})
tilt=Incremental(2.)
for name, rules in [('static',(0,1)),('policy',(HALF,HALF)),('tilts',(tilt,tilt)),('early',(tilt,0)),('late',(1,tilt))]:
    with warnings.catch_warnings(record=True) as ws:
        warnings.simplefilter("always")
        result=ParametricGFormula({"q":DynamicRegimen("q",rules)}, random_state=173).fit(
            frame,outcome="Y",treatment=["A1","A2"],baseline=["W"],time_varying=[[],[]])
        fit=result.fits["q"]
        h=sha256()
        for v in (fit.psi_scaled,fit.influence_curve_scaled,fit.cumulative,fit.cumulative_unbounded,
                  fit.cumulative_numerator,fit.assignment,fit.simulation.variance,
                  *(s.clever for s in fit.steps)):
            h.update(b'None' if v is None else np.asarray(v).tobytes())
        for v in (result.estimates,result.inference_status,result.summary(),[(w.category.__name__,str(w.message)) for w in ws]):
            h.update(str(v).encode())
        print(name,h.hexdigest(),result.inference_status,[w.category.__name__ for w in ws])
