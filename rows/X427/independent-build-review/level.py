import warnings;warnings.simplefilter('ignore')
import sys
from tests.unit.test_ctmle_derivative_support import ALL,_fit
import importlib;T=importlib.import_module("cleverly.estimators.tmle")
f=_fit('stacked',ALL)
def go(t):
    for a in (None,.05,.1):
        e=f.estimator.retarget(f.data,f.nuisance,estimands=('ate',),conditions=f.config.support_conditions,alpha_sig=a)[0]['ate'];print(t,a,e.support.label,e.ci,e.leverage.multiplier)
go('build')
o=T._retarget_config
T._retarget_config=lambda c,**k:o(c,**{**k,'alpha_sig':None})
go('alpha dropped')
