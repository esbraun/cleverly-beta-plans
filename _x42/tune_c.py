"""Scan the packaged law's coefficients (overrides on cleverly.datasets.offers._LAW)."""
import itertools
from cleverly.datasets import offers
import numpy as np
orig = dict(offers._LAW)
for yl, yi, ns, nd in itertools.product((1.6, 2.0), (0.5,), (0.5, 0.8), (2.2,)):
    offers._LAW.update(orig, y_engaged=yl, y_interaction=yi, next_shipping=ns, next_discount=nd)
    offers._truth_table.cache_clear()
    t = offers.offers_truth()
    print(f"yl={yl} yi={yi} ns={ns} nd={nd}: " + " ".join(f"{k[:-1].split('[')[1]}={v:.3f}" for k, v in t.items() if k.startswith("ey")) + f" | wb-none {t['ate_regimen[win_back vs none]']:+.3f} wb-disc {t['ey_regimen[win_back]']-t['ey_regimen[discount]']:+.3f}")
