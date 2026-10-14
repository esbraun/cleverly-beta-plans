"""Primary sizing under the X32a rule for the X32b pilots (400 replicates) vs X32a (2000)."""
import numpy as np
from scipy.stats import beta
from tests.studies import ltmle_repeated_properties as P

def run(cov, pilot, cells, impl):
    count = int(round(cov * pilot))
    covered = {f"c{i}": count for i in range(cells)}
    return P.primary_replicates(covered, pilot, implementations=impl)

for cov in (0.95, 0.945, 0.94, 0.935):
    row = []
    for pilot in (400, 2000):
        for cells, impl, tag in ((26, 2, "SDR 26x2"), (30, 1, "IPSI 30x1")):
            try:
                r = run(cov, pilot, cells, impl)
            except ValueError:
                r = ">50000"
            row.append(f"{tag} pilot={pilot}: R={r}")
    print(f"pilot coverage {cov}: " + "; ".join(row))
# X32a's own pilot reproduces
print("X32a P1 ->", P.primary_replicates(P.PRIMARY_PILOT_COVERED, P.PRIMARY_PILOT_REPLICATES))
# per-cell probabilities at 2400
for R in (2000, 2400, 3200):
    print(R, "bias@0.15", round(P.bias_equivalent_probability(0.15, R), 4), "bias@0", P.bias_equivalent_probability(0.0, R),
          "floor@0.93", round(P.coverage_floor_pass_probability(R, 0.93), 4), "floor@0.92", round(P.coverage_floor_pass_probability(R, 0.92), 4))
