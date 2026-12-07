"""X155 p02: a user-declared DirectRiesz dictionary far above 4,096 columns (point ATE).

R-D4 guards only the default dictionary (`fitted.default and refusal`), so a user sieve or
tensor of the same width goes straight to the design. Run under a memory cap:
  prlimit --as=6000000000 $PY rows/X155/probes/p02_user_dictionary_size.py [sieve|tensor|additive]
"""
import resource
import sys
import time
import warnings

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression

from cleverly import ATE, CausalStudy, PointTreatment
from cleverly.bases import Cosine, Sieve, Tensor
from cleverly.riesz import DirectRiesz
from functools import reduce

warnings.simplefilter("ignore")
kind = sys.argv[1] if len(sys.argv) > 1 else "sieve"
rng = np.random.default_rng(0)
n, d = 600, 8
W = rng.uniform(-1, 1, (n, d))
a = rng.binomial(1, 1 / (1 + np.exp(-W[:, 0])))
y = rng.binomial(1, 1 / (1 + np.exp(-(0.5 * a + W[:, 1]))))
names = [f"W{c}" for c in range(d)]
frame = pd.DataFrame(W, columns=names).assign(A=a, Y=y)
factors = [Cosine([c], 6, domains={c: (-1.0, 1.0)}) for c in names]
tensor = reduce(Tensor, factors)
dictionary = {"sieve": Sieve(tensor, lambda m: 6), "tensor": tensor}[kind]
print("columns", tensor.n_terms)
effect = CausalStudy(frame, design=PointTreatment(outcome="Y", treatment="A", adjustment=names)).identify(ATE())
kw = dict(outcome_learner=LogisticRegression(max_iter=500), representer=DirectRiesz(dictionary=dictionary), random_state=0)
for step in ("planned_fits", "estimate"):
    t0 = time.perf_counter()
    try:
        out = getattr(effect, step)("riesz_tmle", **kw)
        print(step, "ok", out if step == "planned_fits" else out.to_frame().iloc[:, :4])
    except BaseException as exc:  # noqa: BLE001
        print(step, type(exc).__name__, str(exc)[:400])
    print(f"  {time.perf_counter() - t0:.1f}s maxrss {resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e6:.2f} GB")
