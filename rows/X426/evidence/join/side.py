import warnings,hashlib
from tests.unit.test_constant_level import _transform_fit,_positive_pair,_subtract,_slopes
from cleverly.estimators.serialize import dumps,loads
def read(e):
    values=[e.psi,e.variance,e._added,e.plugin_std_error,*e.plugin_interval]
    if e.supplies_inference: values.extend([e.std_error,*e.ci,e.pvalue])
    return [e.inference,e.support.label,e.support.reason,e.interval_scale,*(float(v).hex() for v in values),hashlib.sha256(e.influence_curve.tobytes()).hexdigest()]
for route in ['rule','coin','long']:
 for constant in [False,True]:
    with warnings.catch_warnings(record=True) as ws:
        warnings.simplefilter('always')
        f=_transform_fit(route,constant)
        keys=_positive_pair(f)
        def rows(f):
            for k in keys: yield k,read(f[k])
            yield 'difference',read(f.contrast(_subtract,keys,gradient=_slopes))
            for kind in ['rr','or']:
                for order in [keys,keys[::-1]]:
                    yield kind+str(order),read(f.ratio(*order,kind=kind))
        out=list(rows(f))
        assert out==list(rows(loads(dumps(f))))
        for k,r in out:print(route,constant,k,*r)
        print('warnings',[(w.category.__name__,str(w.message)) for w in ws])
