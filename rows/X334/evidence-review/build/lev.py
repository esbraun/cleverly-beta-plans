# interval_reference at the estimate itself must reproduce ci, with leverage and an added part
import sys; sys.path.insert(0,'/path/to/cleverly-tmle')
from tests.unit.test_correlated_contrast_interval import _pair, with_leverage, LeverageCorrection, interval_reference
import numpy as np
from dataclasses import replace
e=_pair(); c=with_leverage(e,LeverageCorrection(20.,20.,1.))
print(c.leverage.multiplier, e._added/e.variance)
for q in (e,c):
    r=interval_reference(q); r2=interval_reference(q,psi=q.psi,std_error=np.sqrt(q.variance),influence_curve=q.influence_curve)
    r3=interval_reference(q,components=q.components)
    print(q.ci,(r.lower,r.upper),(r2.lower,r2.upper),(r3.lower,r3.upper), q.std_error)
import cleverly.inference.influence as I
q=c
print(q.interval_scale,q._difference_arms() is not None, q.variance, q._default_variance(), q._added)
z=replace(q,components=None,skew_interval=True,variance=q.variance+q._added)
print(z._default_variance(), z.ci, z.std_error, q.std_error, z._added, z.effective_df,q.effective_df)
