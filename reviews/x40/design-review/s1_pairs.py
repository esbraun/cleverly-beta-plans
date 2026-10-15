import sys, time, json
import numpy as np
import cleverly
assert "/home/claude/x40-studies/src" in cleverly.__file__, cleverly.__file__
from tests.studies import mtp_boundaries_properties as P
from tests.studies import mtp_boundaries_common as common
draws = int(sys.argv[1]); n = int(sys.argv[2]); fams = sys.argv[3:] or list(P.NECESSITY)
out = {}
for fam in fams:
    plan, (pos, ctl), _ = P.NECESSITY[fam]
    law = common.LAW_OF[plan]
    name = P.estimand(plan); truth = common.contrast(plan)
    d, c, cs, ds = [], [], [], []
    t0 = time.time()
    for r in range(draws):
        frame = common.SAMPLERS[law](n, 7_770_000 + 1000 * list(P.NECESSITY).index(fam) + r)
        a = P.necessity_fit(fam, frame, control=False)[name]
        b = P.necessity_fit(fam, frame, control=True)[name]
        d.append(a.psi); c.append(b.psi); ds.append(a.std_error); cs.append(b.std_error)
    d, c = np.array(d) - truth, np.array(c) - truth
    sd = np.mean(ds)
    out[fam] = dict(truth=truth, mean_decl_se=sd, mean_ctl_se=float(np.mean(cs)),
        decl_bias_over_se=float(d.mean()/sd), ctl_bias_over_se=float(c.mean()/sd),
        disp_over_se=float((c-d).mean()/sd), disp_sd_over_se=float((c-d).std(ddof=1)/sd),
        ctl_emp_sd_over_se=float(c.std(ddof=1)/sd), decl_emp_sd_over_se=float(d.std(ddof=1)/sd),
        ctl_bias_over_own_sd=float(c.mean()/c.std(ddof=1)), sec=time.time()-t0)
    print(fam, json.dumps(out[fam]), flush=True)
