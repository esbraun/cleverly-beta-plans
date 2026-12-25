"""Finding 3: simultaneous_bands and median_bands called directly on thin coefficients."""
import numpy as np
from common import *  # noqa
from cleverly.inference import simultaneous_bands
from cleverly.inference.multiplier import median_bands
def go(label, res, cluster=None):
    names = [k for k in res.estimates if "[" in k]
    v = next(k for k in names if k.endswith("[V]") or k.endswith(":V]")); e = res.estimates[v]
    print("==", label, "|", describe(e))
    hw = (e.ci[1] - e.ci[0]) / 2
    for ref in ("t", "normal"):
        for sel in ([v], names):
            try:
                b = simultaneous_bands({k: res.estimates[k] for k in sel}, band_reference=ref, random_state=0, cluster=cluster)
                lo, hi = b.bands[v]; print(f"   {ref:6s} {len(sel)} est: band ({lo:.4f}, {hi:.4f}) half-width / interval's = {(hi-lo)/2/hw:.3f} df {(b.reference_df or {}).get(v)}")
            except Exception as x: print(f"   {ref:6s} {len(sel)} est:", type(x).__name__, str(x)[:120])
    if len(res.repeats) > 1:
        per = [r.estimates for r in res.repeats]
        for ref in ("t", "normal"):
            try:
                b = median_bands(per, res.estimates, band_reference=ref, random_state=0, cluster=cluster)
                lo, hi = b.bands[v]; print(f"   median {ref}: ratio {(hi-lo)/2/hw:.3f}")
            except Exception as x: print(f"   median {ref}:", type(x).__name__, str(x)[:120])
    try: b = res.simultaneous; print("   result.simultaneous", b)
    except Exception as x: print("   result.simultaneous", type(x).__name__, str(x)[:100])
fr, rep = design(units())
go("replicates JKn", point(fr, rep)); codes = fr["psu"].to_numpy()
go("clusters", point(fr), codes)
go("replicates, repeats", point(fr, rep, cross_fit=True, n_folds=2, repeats=3))
go("clusters, repeats", point(fr, cross_fit=True, n_folds=2, repeats=3), codes)
rows = fr.copy(); rows["psu"] = np.arange(len(rows)); rows["V"] = (np.arange(len(rows)) < 12) * 1.0
go("refit", point(fr, design(units(), "JKn")[1], msm=MSM.linear(modifiers=("V",)), estimands=["msm"], replicate_variance="refit"))
d2, r2 = design(units(tuple(range(0, 40, 2))))
go("dense level, replicates", point(d2, r2))
r = point(fr, rep, simultaneous=True); print("default band of the fit:", r.simultaneous); print("shown bands", [w for w in r.warnings][:3] if hasattr(r,"warnings") else "")
