"""R4/R5: which reference the max-T statistic reads. For each row: curve_t_reference,
reference_df, the curve df, isf(p/2) against the Wald ratio |psi|/SE, for a continuous and a
binary outcome, in sample and cross-fitted. Result: no row reads a t reference; the gap between
isf(p/2) and the Wald ratio is the p-value inverting the asymmetric skew-t (continuous) or MOVER
(binary difference) interval, as `ParameterEstimate._plugin_wald_test` documents."""
import warnings

import numpy as np
from scipy import stats

from _common import exposures_frame, tmle
from cleverly import rank_exposures

warnings.simplefilter("ignore")
for binary in (False, True):
    for cross in (False, True):
        f = exposures_frame(n=900, m=3, seed=7, effects=[0.25, 0.0, 0.1])
        if binary:
            f["Y"] = (f["Y"] > f["Y"].median()).astype(int)
        res = rank_exposures(f, outcome="Y", candidates=("X0", "X1", "X2"), covariates=("W1", "W2"),
                             estimator=tmle(cross_fit=cross, binary=binary))
        print(f"binary={binary} cross_fit={cross} adjustment_support={res.adjustment_support.label}")
        for e in res:
            est = e.estimate
            wald = abs(est.psi) / est.std_error
            t = stats.norm.isf(est.pvalue / 2)
            print(f"  {e.candidate}: interval_scale={est.interval_scale} curve_t_reference={est.curve_t_reference} reference_df={est.reference_df} "
                  f"test_df={est._test_df()} isf(p/2)={t:.4f} wald={wald:.4f} p={est.pvalue:.3g} "
                  f"normal p={2 * stats.norm.sf(wald):.3g} adj={e.adjusted_pvalue:.4f}")
