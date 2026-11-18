"""The scale-at-2 SE shortfall: one longitudinal arm on fresh seeds.
usage: scale_se.py ARM R lane lanes out.jsonl [fresh|calibration_LTMLE|calibration_SDR]
ARM density (the registered oracle binned density, five folds, current code),
classifier (the calibration default route, support-only steps), classifier_current
(the observed-range rule) or classifier_nosteps."""
import sys, json, time, warnings
sys.path.insert(0, "/home/user/cleverly-tmle"); warnings.simplefilter("ignore")
import numpy as np
from tests.studies import mtp_density_tails_fits as fits, canonical_mtp_density_tails as study
from tests.studies import canonical_longitudinal_mtp as lstudy
from tests.studies.evidence.seeds import stream_seed
import cleverly.longitudinal.sequential as sequential
arm, R, lane, lanes, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
if arm == "classifier_nosteps":
    sequential._policy_steps = lambda *a, **k: None
if arm == "classifier_current":
    sys.path.insert(0, "/home/user/cleverly-beta-plans/rows/Fix-9/probes/pilot-read")
    from steps_rules import observed_range
    sequential._policy_steps = observed_range(sequential._policy_steps)
with open(out, "a") as fh:
    for r in range(lane, R, lanes):
        seeds = sys.argv[6] if len(sys.argv) > 6 else "fresh"
        if seeds == "fresh":
            seed = stream_seed(study.STUDY, "scale_se_fresh", r)
        else:  # a pilot label: calibration_LTMLE or calibration_SDR
            from tests.studies import mtp_density_tails_pilot as pilot
            seed = pilot.seed(seeds, r)
        frame = fits.draw_longitudinal(2_000, seed); t = time.time()
        if arm == "density":
            res = lstudy.fit(frame, lstudy.CROSSFIT)
        else:
            res = fits.fit_longitudinal("LTMLE", frame)
        for est in fits.LONGITUDINAL_ESTIMANDS:
            e = res[est]
            lo, hi = e.ci
            fh.write(json.dumps(dict(arm=arm, r=r, estimand=est, estimate=float(e.psi), se=float(e.std_error),
                                     truth=fits.LONGITUDINAL_TRUTH[est], covered=int(lo <= fits.LONGITUDINAL_TRUTH[est] <= hi),
                                     seconds=time.time() - t)) + "\n")
        fh.flush()
