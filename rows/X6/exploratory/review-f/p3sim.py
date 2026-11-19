import sys, time, warnings
import numpy as np, pandas as pd
from joblib import Parallel, delayed
from tests.studies import continuous_survival_concrete as p
from tests.studies import continuous_survival_law as law

T = p.DECLARED_TARGET
def one(r):
    import os
    os.environ["OMP_NUM_THREADS"]="1"
    frame = law.sample(1000, 900000 + r)
    out = {"r": r}
    for cfg in ("hazard_wrong", "hazard_wrong_factual", "parity"):
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            t0 = time.perf_counter()
            res = p.fit(frame, cfg)
            out[cfg + "_sec"] = time.perf_counter() - t0
        out[cfg] = float(res[T].psi)
        out[cfg + "_init"] = float(res.initial_estimates[T])
        out[cfg + "_se"] = float(res[T].std_error)
        out[cfg + "_steps"] = res.record.steps
        if cfg == "parity":
            for name in p.ESTIMANDS:
                out["se_"+name] = float(res[name].std_error)
    return out
R = int(sys.argv[1])
rows = Parallel(n_jobs=4)(delayed(one)(r) for r in range(R))
df = pd.DataFrame(rows)
df.to_csv(sys.argv[2], index=False)
truth = float(law.TRUTH[T])
for cfg in ("hazard_wrong", "hazard_wrong_factual", "parity"):
    e = df[cfg]; b = e.mean() - truth; s = e.std(ddof=1)
    print(cfg, "bias", round(b,4), "sd", round(s,4), "std_bias", round(b/s,3), "init_bias", round(df[cfg+"_init"].mean()-truth,4), "mean_se", round(df[cfg+"_se"].mean(),4), "steps", df[cfg+"_steps"].mean(), "sec", round(df[cfg+"_sec"].mean(),2))
