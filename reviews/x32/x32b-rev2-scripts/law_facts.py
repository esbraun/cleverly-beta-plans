"""L5, M2: the censoring mechanism of the X32a law (src/cleverly/datasets/longitudinal.py)."""
import itertools
import numpy as np
from scipy.special import expit
from cleverly.datasets.longitudinal import _REPEATED_C, _REPEATED_C1

c1 = [expit(_REPEATED_C1["intercept"] + _REPEATED_C1["w"] * w + _REPEATED_C1["a"] * a) for w in (0, 1, 2) for a in (0, 1)]
print(f"P(C1 = 1 | W, A1): {min(c1):.3f} to {max(c1):.3f} (reads W and A1)")
ct = [expit(_REPEATED_C["intercept"] + _REPEATED_C["l"] * l + _REPEATED_C["y"] * y + _REPEATED_C["a"] * a + _REPEATED_C["y2"] * y2)
      for l, y, a, y2 in itertools.product((0, 1), repeat=4)]
print(f"P(C_t = 1 | L_t, Y_t-1, A_t, Y_t-2), t >= 2: {min(ct):.3f} to {max(ct):.3f}; coefficients {_REPEATED_C}")
