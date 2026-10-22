"""SN1 pre-run SE check: Monte Carlo SD of the SN1 contrast against its mean reported SE.

Seeds 930_000_000 + i lie outside every declared stream of the study.
"""
import sys
sys.path[:0] = ["src", "."]
import numpy as np
from tests.studies import refuter_calibration_longitudinal as s
est, se, cest, cse = [], [], [], []
for i in range(400):
    seed = 930_000_000 + i
    frame = s.draw_end_of_study(1000, seed)
    r = s.fit_cell("SN1", frame, seed)
    e = r[s.CELLS["SN1"].estimand]
    est.append(e.psi); se.append(e.std_error)
    c = r.estimator.refit(r.data.with_outcome(frame["NC"].to_numpy(float), name="NC"), random_state=seed)
    ce = c[s.CELLS["SN1"].estimand]; cest.append(ce.psi); cse.append(ce.std_error)
for label, a, b, truth in (("contrast", est, se, 1.2), ("valid control", cest, cse, 0.0)):
    a, b = np.array(a), np.array(b)
    sd = a.std(ddof=1); k = len(a)
    cov = np.mean(np.abs(a - truth) <= 1.959964 * b)
    print(f"{label}: draws {k}  bias {a.mean()-truth:+.4f} (MC SE {sd/np.sqrt(k):.4f})  MC SD {sd:.4f}  mean SE {b.mean():.4f}  SE ratio {b.mean()/sd:.3f} (SD of ratio ~{1/np.sqrt(2*(k-1)):.3f})  coverage {cov:.3f}")
