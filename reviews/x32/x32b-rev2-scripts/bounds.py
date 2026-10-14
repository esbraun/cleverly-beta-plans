"""One-sided 95% Clopper-Pearson upper bounds of the simulated firing rates quoted in the plan."""
from scipy.stats import beta
for fires, sims, what in ((0, 20000, "IPSI primary n rule"), (0, 20000, "SDR primary n rule"),
                          (8, 20000, "IPSI N1 n rule (0.0004)"), (6, 20000, "IPSI N2 n rule (0.0003)"),
                          (0, 20000, "SDR N1 n rule"), (0, 2000, "fast test WN, 0 fires in 2,000"),
                          (2, 2000, "fast test WN, 2 fires in 2,000"),
                          (8, 1000, "IPSI calibration rule infeasible, pilot 4,000 (calibration_pilot.py)"),
                          (12, 1000, "SDR calibration rule infeasible, pilot 4,000 (calibration_pilot.py)")):
    print(f"{what}: {fires}/{sims}, upper bound {beta.ppf(0.95, fires + 1, sims - fires):.2e}")
