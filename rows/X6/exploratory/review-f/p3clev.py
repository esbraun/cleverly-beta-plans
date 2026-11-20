import sys, warnings, os
import numpy as np, pandas as pd
from joblib import Parallel, delayed
from tests.studies import continuous_survival_concrete as p
from tests.studies import continuous_survival_law as law
T = p.DECLARED_TARGET
def one(r):
    frame = law.sample(1000, 800000 + r)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        res = p.fit(frame, "hazard_wrong")
    return {"r": r, "est": float(res[T].psi), "se": float(res[T].std_error), "init": float(res.initial_estimates[T])}
rows = Parallel(n_jobs=4)(delayed(one)(r) for r in range(int(sys.argv[1])))
df = pd.DataFrame(rows); df.to_csv(sys.argv[2], index=False)
truth = float(law.TRUTH[T]); b = df.est.mean() - truth; s = df.est.std(ddof=1)
print("n draws", len(df), "bias", b, "sd", s, "std_bias", b/s, "se_of_std", np.sqrt((1+(b/s)**2/2)/len(df)), "mean_se", df.se.mean())
