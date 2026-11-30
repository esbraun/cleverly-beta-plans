"""Review 8: the chance that S g2+b1 (must fail on iie, plan 5.3) stays a must-fail cell at the
design test's engine pilot (R_p = 1,000): the rule needs |pilot mean| - 1.645/sqrt(1,000) >= 0.377,
that is |mean| >= 0.429 own SD. The engine pilot's mean ~ N(mu, 1/1,000). mu is taken at the
prediction (0.41, limit 0.456 / own/eff 1.103), at the R = 400 script pilot (0.468), and
predictively over the script pilot, N(0.468, 1/400).
Usage: g2b1_retention.py"""
import numpy as np
from scipy.stats import norm
need = 0.377 + 1.645 / np.sqrt(1000)
for label, mu, sd in (("prediction 0.41", 0.41, 0.0), ("script pilot 0.468", 0.468, 0.0),
                      ("predictive over the script pilot", 0.468, 1 / 20)):
    s = np.sqrt(1 / 1000 + sd ** 2)
    print(f"{label:34s}: P(|mean| >= {need:.3f}) = {norm.sf((need - mu) / s):.3f}")
