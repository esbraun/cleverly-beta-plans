import sys, time, json
import numpy as np
from tests.studies import mtp_boundaries_properties as P
from tests.studies import mtp_boundaries_common as common
n = int(sys.argv[1])
designs = {
    "current": lambda m: np.delete(m, 2, axis=1),
    "no_dose": lambda m: np.delete(m, [4], axis=1),
    "no_dose_no_l2": lambda m: np.delete(m, [2, 4], axis=1),
}
truth = common.contrast("p3"); name = P.estimand("p3")
for seed in (11, 12, 13):
    frame = common.sample_b(n, 9_100_000 + seed)
    for key, d in designs.items():
        common.WrongOutcome._design = staticmethod(d)
        t0 = time.time()
        a = P.necessity_fit("jacobian_necessity", frame, control=False)[name]
        b = P.necessity_fit("jacobian_necessity", frame, control=True)[name]
        print(seed, key, json.dumps(dict(decl=a.psi - truth, ctl=b.psi - truth, se_n2000=a.std_error*np.sqrt(n/2000), sec=time.time()-t0)), flush=True)
