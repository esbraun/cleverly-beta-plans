"""Study-wide pass probability under per-instrument 0.95 targets, and the cost of a study-wide 0.95."""
from tests.studies import ltmle_repeated_properties as P
print("X32a pinned: primary>=0.95, calibration 0.9523, property 0.961 -> product", round(0.95 * 0.9523 * 0.961, 3))
for target in (0.95, 0.95 ** (1 / 3)):
    P.FAMILY_WISE_PASS = target
    r = P.primary_replicates(P.PRIMARY_PILOT_COVERED, P.PRIMARY_PILOT_REPLICATES)
    print(f"target {target:.4f}: X32a primary R = {r}")
