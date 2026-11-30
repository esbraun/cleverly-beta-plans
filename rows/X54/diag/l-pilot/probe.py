"""Which (l) estimates does each clustered family compute, and with which status, at J = 8."""
import warnings, traceback
warnings.simplefilter("ignore")
import numpy as np
from tests.studies import few_cluster_floor_tmle as src
from tests.studies import few_cluster_floor_ltmle as xl
from tests.studies import clustered_longitudinal_laws as law
from tests.studies.clustered_crossfit_ltmle import NODES, ID
from tests.studies import canonical_ltmle_survival_crossfit as surv
from cleverly.msm import MSM

def show(tag, fn):
    try:
        res = fn()
        for name, est in res.items():
            print(f"{tag:45s} {name:45s} {est.inference:32s} df={est.reference_df}")
    except Exception as e:
        print(f"{tag:45s} REFUSED {type(e).__name__}: {str(e)[:300]}")

J = 8
frame = src.draw("unequal_informative", J, 11)
eframe = src.draw("equal10", J, 11)
for fit in ("tmle_in_sample_known", "tmle_stacked_estimated", "tmle_fold_evaluated_known", "drtmle_known"):
    f = eframe if "fold" in fit else frame
    for est in (("att", "atc", "ate"), ("rr", "or", "ate")):
        show(f"{fit} {est}", lambda: dict(src.point_result(fit, f, J, estimands=est).estimates))
# MSM on point TMLE

print("---- msm point")
for fit in ("tmle_in_sample_known", "tmle_stacked_estimated", "drtmle_known"):
    show(f"{fit} msm", lambda: dict(src.point_result(fit, frame, J, estimands=None, msm=MSM.linear()).estimates))
show("fold msm", lambda: dict(src.point_result("tmle_fold_evaluated_known", eframe, J, estimands=None, msm=MSM.linear()).estimates))
