import warnings, time
warnings.simplefilter("ignore")
import numpy as np
from tests.unit import _longitudinal_repeats_support as s
rows = s.repeated_frame()
t=time.time(); r = s.repeated(rows, repeats=3); print("fit", time.time()-t)
print(list(r.estimates)[:20])
for name in list(r.estimates):
    d=[x.estimates[name].psi for x in r.repeats]
    print(name, r[name].psi, np.median(d), np.ptp(d), r[name].inference_status if hasattr(r[name],'inference_status') else '')
print(r.curve(scale="mean").head(20))
b=r.simultaneous; print(type(b), b if b is None else getattr(b,'critical_value',None), getattr(b,'draw_critical_values',None))
print(r.covariance().shape)
print(r.summary())
