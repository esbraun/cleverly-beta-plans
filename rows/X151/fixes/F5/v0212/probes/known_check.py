"""Does a variant replay change a known-g few-cluster fit? (R1s skips a declared mechanism.)

PYTHONPATH=src:. python known_check.py   -- compares each estimate's SE and reference df with the
variance calibration on (shipped) and off (the ``raw`` variant), on two equal10 draws at J = 10.
"""
import sys, warnings
warnings.simplefilter("ignore")
import cleverly.estimators  # noqa
from tests.studies import few_cluster_arm_means as am
tm = sys.modules["cleverly.estimators.tmle"]
for fit in ("drtmle_known", "tmle_in_sample_known", "tmle_stacked_known", "tmle_in_sample_estimated", "tmle_stacked_estimated"):
    worst = 0.0
    for r in range(2):
        f = am.frame_of(fit, am.draw("equal10", 10, 300 + r), 300 + r)
        on = am.fit_estimates(fit, f, 10)
        tm.TMLE._calibrates_variance = False
        try:
            off = am.fit_estimates(fit, f, 10)
        finally:
            tm.TMLE._calibrates_variance = True
        for k in on:
            worst = max(worst, abs(on[k].std_error / off[k].std_error - 1))
    print(f"{fit}: max |SE(calibrated)/SE(raw) - 1| = {worst:.2e}")
