# Review 4 (plan rev 4), M6's fix. 1.1 Groups item 3 and 3.1 fay_adjusted read a Fay design as
# unadjusted when every positive-weight multiplier m = w_r / w is rho or 2 - rho to 1e-4 relative,
# and say rounded agency weights leave relative errors "near 1e-5". This rounds unadjusted Fay
# weights (rho = 0.5) to the integer or to two decimals and reports the largest relative miss of
# m against rho or 2 - rho, and whether the 1e-4 rule reads the file as adjusted.
import numpy as np
rho, tol = 0.5, 1e-4
rng = np.random.default_rng(1)
for median in (50.0, 500.0, 5_000.0, 50_000.0):
    w = rng.lognormal(np.log(median), 0.6, size=5_000)
    for digits in (0, 2):
        up = rng.random(w.size) < 0.5
        wr = np.where(up, (2 - rho) * w, rho * w)
        m = np.round(wr, digits) / np.round(w, digits)
        target = np.where(up, 2 - rho, rho)
        miss = np.abs(m / target - 1)
        print(f"median weight {median:>8.0f} rounded to {digits} dp: max rel miss {miss.max():.2e}, "
              f"rows over 1e-4 {np.mean(miss > tol):.3f} -> reads {'ADJUSTED' if (miss > tol).any() else 'unadjusted'}")
