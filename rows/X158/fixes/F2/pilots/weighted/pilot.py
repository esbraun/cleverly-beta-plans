"""usage: pilot.py link n R out -> fit_dose_hazard on L2 draws of a dedicated property_pilot stream."""
import sys, json, warnings, time
warnings.simplefilter("ignore")
sys.path.insert(0, ".")
from tests.studies import stratified_alternating_law as law
from tests.studies import stratified_incremental_msm_properties as P
from tests.studies.canonical_stratified_incremental_msm import STUDY
from tests.studies.evidence.seeds import stream_seed
link, n, R, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
truth = law.l2_truths(link)
with open(out, "w") as fh:
    for r in range(R):
        seed = stream_seed(STUDY, "property_pilot", "weighted_fluctuation_f2", link, r)
        frame = law.l2_sample(n, seed)
        t = time.time()
        result, conv = P.fit_dose_hazard(frame, link, P.DoseInteraction(link))
        row = {"r": r, "sec": time.time() - t, "conv": bool(conv)}
        for name in truth:
            if name.startswith("msm["):
                row[name] = [float(result[name].psi), float(result[name].std_error)]
        fh.write(json.dumps(row) + "\n"); fh.flush()
