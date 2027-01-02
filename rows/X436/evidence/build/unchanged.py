"""Compare float bytes, statuses, labels and warnings on unchanged fits."""
import hashlib
import warnings
import numpy as np
from tests.unit import test_estimator_invariances as sweep

def describe(name,mode):
    with warnings.catch_warnings(record=True) as log:
        warnings.simplefilter("always")
        obj=sweep.build(name,mode,sweep.prepare(name,mode),[])
        fields=[sweep.metadata(obj),sweep.stored(obj)]
        if hasattr(obj,'in_sample'):
            fields.append(np.asarray(obj.in_sample).tobytes())
            obj=obj.fit
        if name=='curve_ep':
            assert not hasattr(obj,'estimates')
        else:
            for key,e in sweep.estimates(obj).items():
                values,reason=sweep.values(e)
                fields.extend([key,sweep.metadata(e),reason,values.tobytes(),np.asarray(e.influence_curve).tobytes(),e.variance,e.reference_df])
        fields.extend((w.category.__name__,str(w.message)) for w in log)
        print(name,mode,hashlib.sha256(repr(fields).encode()).hexdigest(),flush=True)

for name in [r.name for r in sweep.ROUTES if "Z" in r.cells]+["clustered","multi_arm","direct_ate"]:
    for mode in ("Z","B"):
        describe(name,mode)
