import warnings
warnings.simplefilter("ignore")
import numpy as np
from tests.unit import _longitudinal_repeats_support as s
from cleverly.validation.longitudinal import _max_share_truncated
for n in (600, 2000):
    rows = s.frame(n=n)
    for lo in np.arange(0.01, 0.04, 0.0025):
        for rs in (11, 3, 7, 5):
            r = s.ltmle(rows, repeats=3, g_bounds=(float(lo), 1.0), random_state=rs)
            sh=[round(_max_share_truncated(d.fits),4) for d in r.repeats]
            if sh[0] <= 0.05 and max(sh[1:]) > 0.05:
                print("HIT", n, round(lo,4), rs, sh, flush=True)
