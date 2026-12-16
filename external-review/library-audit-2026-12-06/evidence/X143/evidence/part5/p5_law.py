"""The declared support band of the C12 fit: the harness dose mean plus or minus 6.

Module-level functions, so the fitted result pickles and both processes resolve them by name.
The harness `point` law draws the dose as N(m(x), 1) with m(x) = 0.5 x001 - 0.3 x002 + 0.3 b001,
so the band holds every observed dose and both shifted doses (+0.5, +1.0) with a wide margin.
"""

import numpy as np

HALF_WIDTH = 6.0


def dose_mean(frame):
    return (
        0.5 * np.asarray(frame["x001"], dtype=float)
        - 0.3 * np.asarray(frame["x002"], dtype=float)
        + 0.3 * np.asarray(frame["b001"], dtype=float)
    )


def lower(frame):
    return dose_mean(frame) - HALF_WIDTH


def upper(frame):
    return dose_mean(frame) + HALF_WIDTH
