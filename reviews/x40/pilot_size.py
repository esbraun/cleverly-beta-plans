"""tau's 80% upper bound from a pilot of P draws per arm (median case, true tau = 0), and the R it implies."""
import numpy as np
from scipy.stats import chi2
import importlib.util, sys
spec = importlib.util.spec_from_file_location("pp", "/tmp/claude-0/x40-review/pass_prob.py")
pp = importlib.util.module_from_spec(spec)
import contextlib, io
with contextlib.redirect_stdout(io.StringIO()):
    spec.loader.exec_module(pp)
c = pp.c_fit
for study, arms in (("S1", 7), ("S2", 15)):
    for P in (300, 1000, 2000, 4000):
        sigma = c / np.sqrt(2.0 * P)
        factor = chi2.median(arms - 1) / chi2.ppf(0.2, arms - 1)
        tau_ub = sigma * np.sqrt(max(factor - 1.0, 0.0))
        R, pc, fw = pp.smallest_R(c, 1.0, sigma**2 / arms, tau_ub, arms)
        print(f"{study} arms={arms} pilot={P}/arm: noise SD {sigma:.4f}, tau_UB80 {tau_ub:.4f} -> R={R} (per-cell {pc:.3f}, FW {fw:.3f})")
