import sys, time, json
import numpy as np
from tests.studies import mtp_pricing_properties as P
from tests.studies import mtp_pricing_common as common
name = P.estimand()
for set_name, draws in (("wrong_tau3", 15), ("wrong_tau5", 12), ("split_tau3", 6)):
    tau = P.PAIR_SETS[set_name][0]
    truth = P.truth(tau)
    d, c, dse, cse = [], [], [], []
    t0 = time.time()
    for r in range(draws):
        frame = common.sample(2000, 8_800_000 + 100 * tau + r + (50 if "split" in set_name else 0), tau)
        a, b = P.pair_fits(set_name, frame)
        d.append(a[name].psi - truth); c.append(b[name].psi - truth)
        dse.append(a[name].std_error); cse.append(b[name].std_error)
    d, c, dse, cse = map(np.array, (d, c, dse, cse))
    s = dse.mean()
    print(set_name, json.dumps(dict(
        decl_bias_se=float(d.mean()/s), ctl_bias_se=float(c.mean()/s),
        disp_se=float((c-d).mean()/s), disp_sd_se=float((c-d).std(ddof=1)/s),
        decl_sd_se=float(d.std(ddof=1)/s), ctl_sd_over_ctl_se=float(c.std(ddof=1)/cse.mean()),
        ctl_bias_own_sd=float(c.mean()/c.std(ddof=1)), decl_se=float(s), ctl_se=float(cse.mean()),
        sec=time.time()-t0)), flush=True)
