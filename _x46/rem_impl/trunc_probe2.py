import warnings
warnings.simplefilter("ignore")
import numpy as np
from tests.unit import _longitudinal_repeats_support as s
from cleverly.validation.longitudinal import _max_share_truncated
rows = s.frame(n=600)
for lo in np.arange(0.02, 0.40, 0.02):
    r = s.ltmle(rows, repeats=3, g_bounds=(float(lo), 1.0))
    print(round(lo,3), [round(_max_share_truncated(d.fits),4) for d in r.repeats])
