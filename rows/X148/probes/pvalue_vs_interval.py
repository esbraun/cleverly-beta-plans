"""p-value against interval, and interval contains the point, every family."""
import sys, warnings, json, numpy as np
sys.path.insert(0, "/home/user/cleverly-tmle")
import matplotlib; matplotlib.use("Agg")
from tests.unit.test_plotting_result_matrix import FAMILIES
for name, fit in FAMILIES.items():
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore"); r = fit()
        ests = getattr(r, "estimates", None)
        if ests is None: continue
        bad = []
        for k, e in ests.items():
            try:
                lo, hi = e.ci; p = e.pvalue; psi = e.psi
            except Exception: continue
            scale = getattr(e, "scale", None)
            if not (np.isfinite(lo) and np.isfinite(hi)): continue
            if not (lo - 1e-12 <= psi <= hi + 1e-12): bad.append(f"{k}: psi {psi:.4g} outside [{lo:.4g},{hi:.4g}]")
            null = 1.0 if scale == "ratio" else 0.0
            if p is None or not np.isfinite(p): continue
            alpha = 0.05
            excl = not (lo <= null <= hi)
            if (p < alpha) != excl and abs(p - alpha) > 1e-3:
                bad.append(f"{k}: scale={scale} p={p:.4g} ci=[{lo:.4g},{hi:.4g}] null={null}")
        print(name, "OK" if not bad else json.dumps(bad)[:1200], flush=True)
    except Exception as ex:
        print(name, "ERROR", type(ex).__name__, str(ex)[:150])
