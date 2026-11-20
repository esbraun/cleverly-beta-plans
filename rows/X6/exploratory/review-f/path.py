import sys, warnings, numpy as np, pandas as pd
from joblib import Parallel, delayed
from tests.studies import continuous_survival_concrete as p
from tests.studies import continuous_survival as reg
from tests.studies import continuous_survival_law as law

def run(frame, **change):
    s = p.engine("parity")
    for k, v in change.items():
        setattr(s, k, v)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        with p.logistic_only():
            r = reg.fit_with(frame, s)
    return np.array([r[n].psi for n in p.ESTIMANDS]), r.record.steps, np.array([r[n].std_error for n in p.ESTIMANDS])

def one(r):
    frame = law.sample(1000, 700000 + r)
    base, s0, se = run(frame)
    half, s1, _ = run(frame, step_size=0.05)
    tight, s2, _ = run(frame, tol=p.parity_cutoff(1000) / 4)
    return dict(r=r, d_step=np.abs(half - base).max(), d_tight=np.abs(tight - base).max(),
                arg_step=p.ESTIMANDS[int(np.abs(half-base).argmax())], s0=s0, s1=s1, s2=s2,
                slack=float((se*np.sqrt(1000)).max()/(3*np.sqrt(1000)*np.log(1000))))
rows = Parallel(n_jobs=4)(delayed(one)(r) for r in range(int(sys.argv[1])))
df = pd.DataFrame(rows); df.to_csv(sys.argv[2], index=False)
print(df.describe().T[["mean", "50%", "max"]])
print(df.sort_values("d_step").tail(5))
