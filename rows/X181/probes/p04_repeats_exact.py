"""X181 p04: repeats() on every matrix family that draws it (exact).

The points must be the per-repeat estimates, and the line labelled "Reported estimate (median|mean
of repeats)" must sit at the reported psi, which must equal that median (or mean) of the drawn
points on the scale the label implies. Prints any family where the label's rule does not give
the reported estimate.
"""
import sys, warnings
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
import numpy as np
sys.path.insert(0, ".")
warnings.simplefilter("ignore")
from tests.unit import test_plotting_result_matrix as M
import cleverly.plotting as P

for fam, make in M.FAMILIES.items():
    try:
        res = make()
    except Exception:
        continue
    if len(getattr(res, "repeats", ())) < 2:
        continue
    for name in list(res.to_frame()["estimand"])[:6]:
        plt.close("all")
        try:
            fig = P.repeats(res, name=name)
        except Exception as ex:
            print(f"{fam:30s} {name:36s} refuses {type(ex).__name__}: {str(ex)[:60]}"); continue
        ax = fig.axes[0]
        pts = [l for l in ax.lines if l.get_gid() == "cleverly-repeat-points"][0].get_xdata()
        ref = [l for l in ax.lines if "Reported estimate" in str(l.get_label())]
        lab = ref[0].get_label(); xref = ref[0].get_xdata()[0]
        psi = float(res[name].psi); scale = str(res[name].scale)
        v = np.log(pts) if scale == "ratio" else np.asarray(pts)
        rule = np.median(v) if "median" in lab else np.mean(v)
        if scale == "ratio": rule = np.exp(rule)
        ok = np.isclose(rule, psi, rtol=1e-9, atol=1e-12) and np.isclose(xref, psi)
        print(f"{fam:30s} {name:36s} R={len(pts)} {lab!r:44s} psi={psi:.6g} rule={rule:.6g} {'ok' if ok else '<-- LABEL RULE != REPORTED'}")
