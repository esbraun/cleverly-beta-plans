"""Review 4: per-column score scale mean(|h|) of the IPSI tilt columns at the truth on one law-S
draw (n = 2000), i.e. the divisor of the engine's relative rule (fluctuation/_score.py:147-160).
A scale below 1 makes the relative rule stricter than the pilot's absolute 1e-10 bar by 1/scale.
Usage: r4_colscale.py [law]"""
import sys, numpy as np
sys.path.insert(0, "../plan")
import ownsd, pop
law = sys.argv[1] if len(sys.argv) > 1 else "S"
F = ownsd.LawF(law); d = F.draw(2000, np.random.default_rng(3)); nu = F.truth_arrays(d)
UB, DV, DS, Q2 = ownsd.oracle_pseudo(F, d)
G = nu["G"]; q1 = UB[:, 1] - UB[:, 0]
cols = {"g: q1": q1}
for dl in ownsd.deltas:
    D2 = (dl * G + 1 - G) ** 2
    cols[f"g: d q1/D2 [{dl}]"] = dl * q1 / D2; cols[f"g: d q2/D2 [{dl}]"] = dl * Q2 / D2
A = d["A"].astype(int); ii = np.arange(len(A))
if F.hasZ:
    cols["q: dv"] = DV[ii, A]
for k, v in cols.items():
    print(f"{law} {k:18s} mean|h| {np.mean(np.abs(v)):.4f}  -> relative/absolute factor {1/np.mean(np.abs(v)):.1f}")
