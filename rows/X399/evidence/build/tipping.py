from repro import fit
from cleverly.sensitivity.missingness import tipping_gamma
from unittest.mock import patch
import cleverly.sensitivity.missingness as m
import numpy as np
f=fit()
original=m._tilt_frame
for name in ("par","paf"):
    values=[]
    def capture(*args,**kwargs):
        frame=original(*args,**kwargs)
        assert np.isfinite(frame["ci_lower"]).all() and np.isfinite(frame["ci_upper"]).all()
        values.extend(frame["gamma"])
        return frame
    with patch.object(m,"_tilt_frame",capture):
        tip=tipping_gamma(f,name,use_ci=True,search=(-.1,2.),null_hypothesis=.2 if name=="par" else 1.3)
    assert max(values)==2.
    print(name,tip,len(values),max(values),flush=True)
