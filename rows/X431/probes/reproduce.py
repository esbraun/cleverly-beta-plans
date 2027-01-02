import warnings
import inspect
from cleverly.estimators.serialize import dumps, loads
import numpy as np
import cleverly
from tests.studies import thin_node_supplement as study
from cleverly.longitudinal import sequential as q

cell = study.CELLS["rare_mid"]

def draw(i):
    return study.draw(cell, np.random.default_rng([43190173, 71, i]))

def hidden(r, h):
    e = r.estimates[study.level_name(h)]
    a = e._before_level
    if a is not None and a.supplies_inference and not e.supplies_inference:
        f, = [v for k, v in r.fits.items() if k.endswith(f"t={h}") and "stay" in k]
        return e, a, f

if __name__ == "__main__":
    print(cleverly.__file__)
    source = inspect.getsource(study.fit)
    exec(source.replace('simplefilter("ignore")', 'simplefilter("always")'), study.__dict__)
    for i in range(200):
        with warnings.catch_warnings(record=True) as seen:
            r = study.fit(cell, draw(i))
        hit = hidden(r, 3)
        if hit:
            e, a, f = hit
            print(i, q.constant_levels(r.data, f), study.truth(cell, 3))
            print(e, e.psi, e.inference, a.ci, [w.category.__name__ for w in seen])
            b = loads(dumps(r)).estimates[e.name]
            assert (b.psi,b.inference,b.supplies_inference)==(e.psi,e.inference,False)
            break
