"""Replay a fixed panel and a baseline decision held at visit two."""
import numpy as np,warnings
from tests.unit import test_mtp_route_operations as t
from cleverly.longitudinal import LTMLE,SDR,DynamicRegimen
from cleverly.estimators.serialize import dumps,loads
from cleverly.interventions import Shift
from cleverly.exceptions import CapabilityError
from check import sample,LogisticRegression
from sklearn.linear_model import LinearRegression
warnings.simplefilter('ignore')
_,f=sample(49)
f['B']=.3*f.A+np.sin(np.arange(len(f)))+2
lr=LogisticRegression(max_iter=1000)
for held in [False,True]:
    for cls in [LTMLE,SDR]:
        plans={k:DynamicRegimen(k,(p,)*(1 if held else 2)) for k,p in [('natural',Shift(0.,cap=None)),('up',Shift(.2,cap=4.))]}
        z=cls(plans,reference='natural',outcome_learner=lr,treatment_learner=lr,pseudo_learner=LinearRegression(),random_state=42199173,simultaneous=False,density_bins=6,n_folds=1,ratio='density').fit(f,outcome='Y',weights='wt',treatment='A' if held else ['A','B'],baseline=['W'],time_varying=[[],[]],continuous_treatment=['A'] if held else ['A','B'])
        assert z.data.is_held_node(2)==held
        assert len(z.mechanism.densities)==(1 if held else 2)
        for name,x in z.estimates.items(): np.testing.assert_array_equal(x.influence_curve[500:],0)
        for result in (z,loads(dumps(z))):
            try:
                frame=t._sweep(result)
                for k,rows in frame.groupby('estimand'):
                    assert abs(rows.loc[rows.is_fitted_bound,'psi'].iloc[0]-z.estimates[k].psi)<1e-10
            except CapabilityError as ex: print(type(ex).__name__,str(ex)[:90])
        print(cls.__name__,'held',held,'checked',flush=True)
        if not held and cls is LTMLE:
            t._refute(z)
            print('refutation completed',flush=True)
            op='simulated_confounding'
            if z.sensitivity.capability(op).available:
                kw=dict(t.sweep.sweep_arguments(z).get(op,{}))
                kw['random_state']=42199173
                z.sensitivity.simulated_confounding(**kw)
                print('sensitivity completed')
