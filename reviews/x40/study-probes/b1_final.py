import sys, time, json
import numpy as np
from tests.studies import mtp_boundaries_properties as P
from tests.studies import mtp_boundaries_common as common
from tests.studies import mtp_study_tools as tools
draws = int(sys.argv[1]); outcomes = sys.argv[2:]
fam = "jacobian_necessity"; name = P.estimand("p3"); truth = common.contrast("p3")
for outcome in outcomes:
    P.NECESSITY_OUTCOME[fam] = outcome
    d, c = [], []
    t0 = time.time()
    for r in range(draws):
        frame = common.sample_b(2000, 7_770_000 + r)
        d.append(P.necessity_fit(fam, frame, control=False)[name].psi)
        c.append(P.necessity_fit(fam, frame, control=True)[name].psi)
    d, c = np.array(d), np.array(c)
    reading = tools.pair_reading(d, c, np.full(draws, truth), P.NECESSITY_REPLICATES)
    print(outcome, json.dumps({k: float(v) if np.ndim(v) == 0 else v for k, v in reading.items()}), "sec", round(time.time() - t0), flush=True)
