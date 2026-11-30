"""Rev 2 check (M4): per-cell and per-key pass probabilities of G1 and G2 by R, for keys of many cells."""
from tests.studies.few_cluster_floor import g1_pass_probability as g1, bias_pass_probability as g2
for c in (0.93, 0.925, 0.92):
    for R in (3000, 6000, 8000, 10000, 12000, 16000):
        p = g1(c, R) * g2(0.10, R)
        print(f"cov {c} R {R:6d} cell {p:.5f} key60 {p**60:.3f} key180 {p**180:.3f} key400 {p**400:.3f}")
print("g2 at 0.19:", {R: round(g2(0.19, R), 4) for R in (6000, 8000, 10000, 12000, 16000)})
