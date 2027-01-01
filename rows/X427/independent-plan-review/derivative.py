"""Derivative C-TMLE: label of a direct retarget, at the fit and at other bounds."""
import warnings;warnings.simplefilter('ignore')
import cleverly
from tests.unit.test_ctmle_derivative_support import _fit,ALL
f=_fit('stacked',ALL);d=f.repeats[0]
def show(l,e): print(l,e['ate'].support.label,e['ate'].inference,tuple(round(x,5) for x in e['ate'].ci),e['ate'].leverage is not None)
show('fit',f.estimates)
R=f.estimator.retarget
b=f.config.g_bounds;print(b)
import dataclasses
plain=dataclasses.replace(d.nuisance,treatment_partner=None,targeting_outcome=None)
for l,k,n in(('same',{},d.nuisance),('given',dict(g_bounds=b),d.nuisance),('ate only',dict(estimands=('ate',)),d.nuisance),('tighter',dict(g_bounds=(.2,.8)),d.nuisance),('no partner',{},plain),('alpha .1',dict(alpha_sig=.1),d.nuisance)):
    try:show(l,R(f.data,n,**(dict(estimands=ALL)|k))[0])
    except Exception as q:print(l,type(q).__name__,str(q)[:200])
