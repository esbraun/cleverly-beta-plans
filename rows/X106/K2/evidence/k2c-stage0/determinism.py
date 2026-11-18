"""Is main's penalty_path bitwise reproducible run to run in one process (binary, n=66,667, p=20)?"""
import os
for v in ("OMP", "OPENBLAS", "MKL"):
    os.environ[f"{v}_NUM_THREADS"] = "1"
import numpy as np
from proto import data, run
x, t, wt = data(66_667, 20, 2)
ref = run(x, t, wt, 2)[1]
for i in range(3):
    fits = run(x, t, wt, 2)[1]
    print(i, all(a.coef.tobytes() == b.coef.tobytes() and a.intercept.tobytes() == b.intercept.tobytes() for a, b in zip(ref, fits)))
