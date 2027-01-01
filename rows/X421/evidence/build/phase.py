"""Compare both passes and both fills. Run once per checkout."""
import warnings,hashlib
import numpy as np
from tests.unit import test_two_phase as t
import cleverly.estimators._nuisance as nu
from cleverly.interventions import Shift
original=nu.fit_conditional_density
def trace(*a,**kw):
    d,*_=out=original(*a,**kw)
    grids.append((d.edges.tobytes(),d.occupied.tobytes(),d.bin_probabilities.tobytes()))
    return out
nu.fit_conditional_density=trace
def digest(value):
    return hashlib.sha256(repr(value).encode()).hexdigest()
for cross in (False,True):
    for fill in (t._SHIPPED_FILL,t._far_fill):
        t.two_phase._fill_value=fill
        grids=[]
        frame=t.law.dose_cohort(900,4)
        with warnings.catch_warnings(record=True) as ws:
            warnings.simplefilter("always")
            z=t._glm(cross_fit=cross,n_folds=5,policies=[Shift(.5,cap=None)],ratio="density",density_bins=8).fit(frame,**t._design()).single()
        assert z.data.n==900 and len(grids)==2
        print(cross,fill.__name__,len(grids),digest(grids),digest([(k,x.psi,x.plugin_interval,x.inference,x.support.label,x.influence_curve.tobytes()) for k,x in z.estimates.items()]),digest([(w.category.__name__,str(w.message)) for w in ws]))
