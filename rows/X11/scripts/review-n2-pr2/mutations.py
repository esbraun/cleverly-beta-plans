"""pytest plugin: apply one mutation named by REVIEW_MUTATION before the tests import ov.

Usage: REVIEW_MUTATION=<name> pytest -p mutations ...   (with this directory on PYTHONPATH)
"""
import os

import numpy as np

from cleverly.sensitivity import omitted_variable as ov

name = os.environ.get("REVIEW_MUTATION", "")
if name == "drop_sigma2":
    orig = ov._limit_scales
    def _limit_scales(sigma2, psi_sigma2, *a):
        return orig(sigma2, np.zeros_like(psi_sigma2), *a)
    ov._limit_scales = _limit_scales
elif name == "upper_no_share":
    ov._share_term = lambda value, rows, share, weights: np.zeros(rows.shape[0])
elif name == "fold_share_sign":
    orig_c = ov._conditioning_share_influence
    orig_f = ov._fold_norm_limit
    def _fold_norm_limit(result, repeat, parameter):
        ov._conditioning_share_influence = lambda v, *a: -orig_c(v, *a)
        try:
            return orig_f(result, repeat, parameter)
        finally:
            ov._conditioning_share_influence = orig_c
    ov._fold_norm_limit = _fold_norm_limit
elif name == "upper_curve_x3":
    orig_u = ov._upper_limit_scale
    def _upper_limit_scale(*a):
        v, c, n = orig_u(*a)
        return v, 3.0 * c, n
    ov._upper_limit_scale = _upper_limit_scale
elif name == "nu_curve_x3":
    orig_n = ov._fold_norm_limit
    def _fold_norm_limit2(*a):
        v, c = orig_n(*a)
        return v, None if c is None else 3.0 * c
    ov._fold_norm_limit = _fold_norm_limit2
elif name == "sanity_nu_value_x2":
    orig_s = ov._fold_norm_limit
    def _fold_norm_limit3(*a):
        v, c = orig_s(*a)
        return (None if v is None else 2.0 * v), c
    ov._fold_norm_limit = _fold_norm_limit3
