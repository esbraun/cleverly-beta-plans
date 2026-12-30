"""X394 build review: the same restricted difference in weeks and in days. Run in cleverly-tmle with PYTHONPATH=."""
import warnings; warnings.simplefilter("ignore")
from dataclasses import replace
import numpy as np
from tests.unit import test_longitudinal_parameter_names as t
from cleverly.longitudinal.estimator import LTMLE
from cleverly.datasets import make_longitudinal_survival
for n,seed in ((140,0),(1000,1),(1000,2)):
    f=make_longitudinal_survival(n=n,seed=seed)[0]; P={"never":0,"always":1}
    a=LTMLE(P,restricted_horizons=(2,),**t.OPTS).fit(f,**t.COLS)
    b=LTMLE(P,restricted_horizons=(14,),**t.OPTS).fit(replace(a.data,time_grid=(7.,14.)))
    k="rmst_regimen[always vs never @ t=2]"; x,y=a.estimates[k],b.estimates[k]
    r=np.corrcoef(*[a.estimates[f"risk_regimen[{p} @ t=1]"].influence_curve for p in P])[0,1]
    print(n,seed,"r",round(r,3),"7 x weeks",np.round(7*np.array(x.plugin_interval),4),"days",np.round(y.plugin_interval,4),"components",x.components is not None,y.components is not None,x.support.label,y.support.label)
