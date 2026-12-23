"""X231 paired probe: SN1's subset rule in refuter_calibration_longitudinal.

``rho = scatter / (SE c)`` and the refits' scatter reads point estimates, which the correction does
not move. So the corrected ``rho`` is the committed one over the corrected-to-first-order SE ratio
of the same base fit. The first-order SE is rebuilt from ``psi_curve``.
"""
import sys, warnings
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0, '/home/user/cleverly-tmle')
import numpy as np, pandas as pd
from cleverly.inference.influence import influence_variance
from tests.studies import refuter_calibration_longitudinal as R
from tests.studies.refuter_calibration_longitudinal_properties import _draw
ROWS = '/home/user/cleverly-tmle/tests/canonical/refuter_calibration_longitudinal/property-replicates.parquet'
def one(trial):
    with warnings.catch_warnings():
        warnings.simplefilter('ignore')
        r = R.fit_cell('SN1', _draw('SN1', trial), R.trial_seed('property_fit', 'SN1', trial))
    e = r[R.CELLS['SN1'].estimand]
    # intercept blips: the regimen contrast sums both columns of the first-order curve
    return trial, e.std_error / np.sqrt(influence_variance(r.psi_curve.sum(axis=1)))
if __name__ == '__main__':
    rows = pd.read_parquet(ROWS); s = rows[rows.cell == 'SN1__subset'].set_index('replicate')
    with ProcessPoolExecutor(4) as ex: ratio = pd.Series(dict(ex.map(one, range(200), chunksize=10)))
    print('SE ratio', ratio.describe().round(5).to_dict())
    old = [R.rescaled_subset(v, 1.0).rejected for v in s.estimate]
    new = [R.rescaled_subset(s.estimate[t], ratio[t]).rejected for t in s.index]
    print('recomputed committed', sum(old), 'committed', int(s.rejected.sum()), 'corrected', sum(new), 'of 200')
