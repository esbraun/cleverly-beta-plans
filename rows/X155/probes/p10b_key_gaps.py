"""X155 p10b: direct settings outside the support key (penalty, c2, inner_folds, user sieve schedule)
read `supported`; how far do their numbers move? Same law as p10.
  $PY rows/X155/probes/p10b_key_gaps.py
"""
import warnings

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression

from cleverly import ATE, CausalStudy, PointTreatment
from cleverly.bases import Cosine, Indicators, Sieve, Tensor
from cleverly.riesz import DirectRiesz

warnings.simplefilter("ignore")
rng = np.random.default_rng(3)
n = 1200
w1, w2 = rng.uniform(-1, 1, n), rng.uniform(-1, 1, n)
z = rng.binomial(1, 0.5, n).astype(float)
a = rng.binomial(1, 1 / (1 + np.exp(-(0.8 * w1 - 0.5 * w2 + 0.4 * z))))
y = rng.binomial(1, 1 / (1 + np.exp(-(-0.2 + 0.8 * a + w1 * w2 + 0.3 * z))))
frame = pd.DataFrame({"Y": y, "A": a, "W1": w1, "W2": w2, "Z": z})
eff = CausalStudy(frame, design=PointTreatment(outcome="Y", treatment="A", adjustment=("W1", "W2", "Z"))).identify(ATE())
cos = {c: Cosine([c], 1, domains={c: (-1.0, 1.0)}) for c in ("W1", "W2")}
slow = Sieve(Tensor(Tensor(cos["W1"], cos["W2"]), Indicators("Z", (0.0, 1.0))), lambda m: 1 + int(np.log10(np.log10(m))))
for name, rep in [("default", DirectRiesz()), ("penalty=50", DirectRiesz(penalty=50.0)),
                  ("penalty=1000", DirectRiesz(penalty=1000.0)), ("penalty=5", DirectRiesz(penalty=5.0)), ("penalty=2", DirectRiesz(penalty=2.0)), ("penalty=0.01", DirectRiesz(penalty=0.01)), ("c2=0.99", DirectRiesz(c2=0.99)),
                  ("inner_folds=2", DirectRiesz(inner_folds=2)), ("slow user sieve", DirectRiesz(dictionary=slow))]:
    try:
        f = eff.estimate("riesz_tmle", outcome_learner=LogisticRegression(max_iter=1000), representer=rep, random_state=0).to_frame()
    except Exception as exc:  # noqa: BLE001
        print(f"{name:18s} {type(exc).__name__}: {str(exc)[:120]}")
        continue
    r = f.iloc[0]
    print(f"{name:18s} psi={r['psi']:.4f} se={r.get('std_err', r.get('se', float('nan')))} {r['support']} cols={list(f.columns)[:6]}")
