"""usage: wrong.py ROOT link start stop out : wrong-outcome fits on Rev 7 wrong-outcome pilot stream (same draws as Rev 7)."""
import sys, json, warnings, time
warnings.simplefilter("ignore")
root, link, a, b, out = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
sys.path.insert(0, root); sys.path.insert(0, root + "/src")
from tests.studies import stratified_alternating_law as law
from tests.studies import stratified_incremental_msm_properties as P
from tests.studies.canonical_stratified_incremental_msm import STUDY
from tests.studies.evidence.seeds import stream_seed
import cleverly; assert cleverly.__file__.startswith(root), cleverly.__file__
truth = law.l2_truths(link)
terms = list(P.CONTINUOUS_TERMS.values())
with open(out, "w") as fh:
    for r in range(a, b):
        frame = law.l2_sample(2000, stream_seed(STUDY, "property_pilot", "double_robustness", f"dose_wrong_{link}", r))
        t = time.time()
        res, conv = P.fit_dose_hazard(frame, link, P.DoseWithoutV(link))
        rem = P.first_order_remainder(res, frame, link, P.DoseWithoutV(link))
        row = {"r": r, "sec": time.time() - t, "conv": bool(conv)}
        for name in truth:
            if not name.startswith("msm["): continue
            scope = None
            if "[V=" in name: scope = int(name.split("[V=")[1][0])
            term = 0 if "(intercept)" in name else 1
            row[name] = [float(res[name].psi), float(res[name].std_error), rem[name],
                         P.initial_projection(res, frame, scope, term)]
        fh.write(json.dumps(row) + "\n"); fh.flush()
