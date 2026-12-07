"""X181 p06: does influence() say "not the reported variance" whenever the stored curve is not it?

For each family: the variance the drawn curve implies (influence_variance of the stored curve, with
the fit's clusters) against the reported std_err^2 on the inference scale, and whether notes(fig)
carry a "not the reported variance" line. A mismatch with no such line is a finding.
"""
import sys, warnings
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
sys.path.insert(0, ".")
warnings.simplefilter("ignore")
from tests.unit import test_plotting_result_matrix as M
from tests.unit import _capability_sweep_support as S
from cleverly.inference.cluster import influence_variance
import cleverly.plotting as P

extra = {n: getattr(S, n) for n in ("fit_replicate_brr_refit", "fit_replicate_fay_crossfit", "fit_replicate_jkn_missing", "fit_replicate_brr_repeats") if hasattr(S, n)}
fams = dict(M.FAMILIES); fams.update(extra)
only = sys.argv[1:]
for fam, make in fams.items():
    if only and fam not in only: continue
    try:
        res = make()
    except Exception as ex:
        print(f"{fam:44s} FIT {type(ex).__name__}"); continue
    try:
        ests = list(res.estimates.values()) if hasattr(res, "estimates") and isinstance(res.estimates, dict) else None
    except Exception:
        ests = None
    try:
        frame = res.to_frame()
        names = list(frame["estimand"])
    except Exception:
        continue
    for name in names[:3]:
        plt.close("all")
        try:
            fig = P.influence(res, name=name)
        except Exception as ex:
            print(f"{fam:44s} {name:24s} refuses {type(ex).__name__}: {str(ex)[:70]}"); continue
        try:
            est = res[name]
        except Exception:
            print(f"{fam:44s} {name:24s} draws, estimate not indexable"); continue
        curve = np.asarray(est.influence_curve, float)
        cl = None
        for attr in ("cluster", "clusters"):
            c = getattr(getattr(res, "data", None), attr, None)
            if c is not None and np.asarray(c).size == curve.size and int(est.n_clusters) < int(est.n):
                cl = np.asarray(c)
        try:
            v = influence_variance(curve, cl)
        except Exception as ex:
            v = float("nan")
        se2 = float(est.std_error) ** 2
        note = any("not the reported variance" in s for s in P.notes(fig))
        ratio = v / se2 if se2 > 0 else float("nan")
        flag = "" if (abs(ratio - 1) < 1e-6 or note) else "  <-- MISMATCH, no note"
        print(f"{fam:44s} {name:24s} curve_var/se^2={ratio:.6f} note={note}{flag}")
