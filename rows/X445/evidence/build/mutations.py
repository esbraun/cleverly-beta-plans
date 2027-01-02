"""Run each changed function in isolation and restore the live module after each test."""
import inspect
import pytest
import warnings
from cleverly.inference import _hidden as h
from tests.unit.test_policy_ratio_interval import test_missing_gradient_prefixes
source = inspect.getsource(h._linear_bound)
credit = 'credit = _cluster_credit(np.where(seen, residual, 0.0), units)'
cases = {
    'square before grouping': (credit, credit.replace('units)', 'np.arange(len(units)))')),
    'separate credit': (credit, 'credit = sum(_cluster_credit(np.where(seen, l*r.residuals[0],0.), units) for l,r in zip(coefficients, records, strict=True))'),
    'absolute slopes': ('p = records[0].population','slopes = list(map(abs,slopes))\n    p = records[0].population'),
    'omit empty': ('ordered = rows[idx]', 'keep = ~np.isnan(v0)\n            end, v0, q = end[keep], v0[keep], q[keep]\n            ordered = rows[idx]'),
    'no free': ('if include_free and empty.any():','if False:'),
    'swap slopes': ('p = records[0].population','slopes = slopes[::-1]\n    p = records[0].population'),
    'drop carry': ('carry[i // 2],','np.zeros_like(carry[i // 2]),'),
}
warnings.simplefilter('ignore')
original = h._linear_bound
for name,(old,new) in cases.items():
    assert source.count(old)==1
    namespace = vars(h).copy()
    namespace["_CUT_BLOCK"] = 1
    exec('from __future__ import annotations\n'+source.replace(old,new),namespace)
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(h,'_linear_bound',namespace['_linear_bound'])
        try:
            test_missing_gradient_prefixes(patch)
        except AssertionError as e:
            print(name,'failed as required',str(e)[:110],flush=True)
        else:
            print(name,'SURVIVED',flush=True)
    assert h._linear_bound is original
with pytest.MonkeyPatch.context() as patch:
    test_missing_gradient_prefixes(patch)
print('restored pass')
