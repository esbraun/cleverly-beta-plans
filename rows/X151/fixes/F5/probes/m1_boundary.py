"""X151-F5 plan rev 4.1, review minor m1 (no fits): the boundary fallback at a per-row trigger of 0.9875.

Plan section 7 held each of the four boundary rows to a Jeffreys predictive pass of at least 0.95 at
8000 supported replicates, outside the family-wise raise; four rows each at 0.95 pass together with
probability about 0.81. Rev 4.1 holds each row to 0.9875, so the four pass together with
probability at least 0.95 by the union bound. This recomputes `oc_floor2.py` part C1's fallback
firing probability (a row moves when its predictive at the 8000-supported cap is below the trigger)
at both triggers, with the same pass curve, prior and D3 boundary sizes.
"""
import numpy as np
from scipy.stats import beta, binom


def pass_curve(n, ps):
    xs = np.arange(n + 1)
    xmin = xs[beta.ppf(0.005, np.maximum(xs, 1e-9), n - xs + 1) >= 0.92][0]
    return 1 - binom.cdf(xmin - 1, n, ps)


pg = np.linspace(0.85, 0.999, 3000)
cap = pass_curve(8000, pg)
print("Boundary fallback at the 8000-supported cap: P(fire) by trigger")
for share in (0.5, 0.7, 0.9):
    nd3 = int(2000 * share)
    xs = np.arange(nd3 + 1)
    with np.errstate(invalid="ignore"):
        post = beta.pdf(pg[None, :], xs[:, None] + 0.5, nd3 - xs[:, None] + 0.5)
        post = np.nan_to_num(post / post.sum(1, keepdims=True))
    pred = post @ cap
    for pt in (0.95, 0.945, 0.94, 0.935):
        w = binom.pmf(xs, nd3, pt)
        f95, f9875 = w[pred < 0.95].sum(), w[pred < 0.9875].sum()
        print(f"  D3 share {share} (boundary n {nd3}), true {pt}: fires {f95:.3f} at trigger 0.95, "
              f"{f9875:.3f} at 0.9875; true pass at cap {pass_curve(8000, pt):.4f}")
print("Joint pass of four rows each at the trigger: 0.95 -> %.3f; 0.9875 -> %.3f (union bound >= %.3f)"
      % (0.95 ** 4, 0.9875 ** 4, 1 - 4 * 0.0125))
