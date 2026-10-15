import sys, time, json
import numpy as np
from tests.studies import mtp_boundaries_properties as P
from tests.studies import mtp_boundaries_common as common
draws = int(sys.argv[1]); keys = sys.argv[2:]
designs = {
    "current": lambda m: np.delete(m, 2, axis=1),
    "no_dose": lambda m: np.delete(m, [4], axis=1),
    "no_dose_no_l2": lambda m: np.delete(m, [2, 4], axis=1),
}
fam = "jacobian_necessity"; name = P.estimand("p3"); truth = common.contrast("p3")
for key in keys:
    common.WrongOutcome._design = staticmethod(designs[key])
    d, c, ds = [], [], []
    t0 = time.time()
    for r in range(draws):
        frame = common.sample_b(2000, 7_770_000 + r)
        a = P.necessity_fit(fam, frame, control=False)[name]
        b = P.necessity_fit(fam, frame, control=True)[name]
        d.append(a.psi - truth); c.append(b.psi - truth); ds.append(a.std_error)
    d, c = np.array(d), np.array(c)
    print(key, json.dumps(dict(pos_bias_own=d.mean()/d.std(ddof=1), ctl_bias_own=c.mean()/c.std(ddof=1),
        disp_over_pos_sd=(c-d).mean()/d.std(ddof=1), disp_mc_se=(c-d).std(ddof=1)/np.sqrt(draws)/d.std(ddof=1),
        se_over_sd=np.mean(ds)/d.std(ddof=1), sec=time.time()-t0)), flush=True)
