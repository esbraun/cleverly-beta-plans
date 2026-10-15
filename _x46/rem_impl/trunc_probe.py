import warnings
warnings.simplefilter("ignore")
import numpy as np
from tests.unit import _longitudinal_repeats_support as s
from cleverly.validation.longitudinal import _max_share_truncated
rows = s.frame()
for lo in np.arange(0.05, 0.40, 0.01):
    for rs in (11, 3, 7):
        r = s.ltmle(rows, repeats=3, g_bounds=(float(lo), 1.0), random_state=rs)
        shares = [ _max_share_truncated(d.fits) for d in r.repeats]
        if shares[0] <= 0.05 and max(shares[1:]) > 0.05:
            print("HIT", round(lo,3), rs, shares)
        
