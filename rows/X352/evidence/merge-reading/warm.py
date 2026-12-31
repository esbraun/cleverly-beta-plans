"""Before pytest, fill two ordinary quadrature cache entries in smaller batches."""
from unittest.mock import patch
import numpy as np
from tests.studies import mtp_pricing_common as pricing

pdf = pricing.tn_pdf


def small_pdf(a, mean, low, high):
    if np.shape(mean) != (96, 288, 1):
        return pdf(a, mean, low, high)
    out = np.empty(np.broadcast_shapes(np.shape(a), np.shape(mean)))
    for i in range(0, 96, 4):
        out[i:i+4] = pdf(a, mean[i:i+4], low, high)
    return out


with patch.object(pricing, "tn_pdf", small_pdf):
    for label in ("price_down", pricing.REFERENCE):
        print(label, pricing.truth(2, f"ey[{label}]"), flush=True)
assert pricing.tn_pdf is pdf
