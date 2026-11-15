"""Re-read classifier labels under a step rule.
usage: steps_reread.py LABEL RULE SEEDS R lane lanes out.jsonl
LABEL classifier_<case>_n2000 or calibration_classifier_<law>; RULE support|current;
SEEDS pilot (pilot.seed) or fresh (stream_seed(STUDY, "support_steps_fresh", LABEL, r))."""
import sys, json, time, warnings
sys.path.insert(0, "/home/user/cleverly-tmle"); sys.path.insert(0, "/home/user/cleverly-beta-plans/rows/Fix-9/probes/pilot-read")
warnings.simplefilter("ignore")
from tests import mtp_density_tails_law as law
from tests.studies import mtp_density_tails_fits as fits, mtp_density_tails_pilot as pilot, canonical_mtp_density_tails as study
from tests.studies.evidence.seeds import stream_seed
from steps_rules import rule
label, rname, seeds, R, lane, lanes, out = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), int(sys.argv[5]), int(sys.argv[6]), sys.argv[7]
kind, case, n, _ = pilot.PILOTS[label]
truth = fits.truth(case)
with open(out, "a") as fh:
    for r in range(lane, R, lanes):
        seed = pilot.seed(label, r) if seeds == "pilot" else stream_seed(study.STUDY, "support_steps_fresh", label, r)
        frame = law.draw(fits.law_of(case), n, seed); t = time.time()
        with rule(rname):
            fit = fits.fit_classifier(case, frame)
        lo, hi = fit.ci
        row = dict(label=label, case=case, rule=rname, seeds=seeds, r=r, ratio_error=fits.ratio_error(case, fit.ratio, frame),
                   ic_gap=fits.ic_gap(case, frame, fit), estimate=fit.estimate, se=fit.std_error, truth=truth,
                   covered=int(lo <= truth <= hi), seconds=time.time() - t)
        fh.write(json.dumps(row) + "\n"); fh.flush()
