"""X156 p10: T4 exact policy maps at the cap, a real float32 dose and covariates (C2), and the
true maximum density ratio behind p07's density-route tail reading.

Run: python -I p10_maps_dtypes_tails.py
"""
import sys, os, warnings
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
warnings.simplefilter("ignore")
import numpy as np
import _law as L
from cleverly import CausalStudy, ModifiedTreatmentPolicy as MTP
from cleverly.interventions import Shift, Scale

print("== exact maps at the cap")
a = np.array([0.0, 1.0, np.nextafter(1.0, 2.0), 1.5, 2.0, -3.0])
moved, held = Shift(0.5, cap=1.5).apply(a)
want = np.where(a + 0.5 > 1.5, a, a + 0.5)
print("   Shift(0.5, cap=1.5):", moved.tolist(), held.tolist(), "exact:", bool(np.array_equal(moved, want)),
      "at the cap moves:", bool(moved[1] == 1.5 and not held[1]), "just above holds:", bool(held[2]))
b = np.array([0.0, 1.0, 5 / 3, np.nextafter(5 / 3, 2.0), 2.0, -2.0])
moved, held = Scale(1.2, cap=2.0).apply(b)
want = np.where(b * 1.2 > 2.0, b, b * 1.2)
print("   Scale(1.2, cap=2.0):", [round(x, 12) for x in moved.tolist()], held.tolist(), "exact:", bool(np.array_equal(moved, want)))

print("== real float32 dose and covariates (in sample)")
f = L.draw(1500, 11)
f32 = f.astype({"A": "float32", "W1": "float32", "W2": "float32"})
f64 = f32.astype("float64")
pol = MTP([Shift(0.5, cap=None)])
for route, kw in (("classifier", {}), ("density", {"ratio": "density", "density_bins": 20})):
    r32 = CausalStudy(f32, design=L.design()).estimate(pol, **L.learners(), random_state=4, cross_fit=False, **kw)
    r64 = CausalStudy(f64, design=L.design()).estimate(pol, **L.learners(), random_state=4, cross_fit=False, **kw)
    d = np.abs(r32.to_frame()[["psi", "std_err"]].to_numpy() - r64.to_frame()[["psi", "std_err"]].to_numpy()).max()
    print(f"   {route}: float32 frame vs the same values as float64: max |diff| = {d:.3g}")

print("== true ratio for p07's draw (L.draw(4000, 5), Shift(+0.5) uncapped)")
f = L.draw(4000, 5)
mu = 0.5 * f.W1 - 0.3 * f.W2
z = (f.A - mu).to_numpy()
true = np.exp(0.5 * z - 0.125)  # N(mu,1): g(a - 0.5 | w) / g(a | w)
print(f"   true ratio: max {true.max():.2f}, mean {true.mean():.4f}, rows above 10: {(true > 10).sum()}")
r = CausalStudy(f, design=L.design()).estimate(MTP([Shift(0.5, cap=None)]), **L.learners(), random_state=4,
                                              ratio="density", density_bins=20)
s = r.diagnostics.support()["+0.5"]
print(f"   density route report: max {float(s.max_ratio):.2f}, mean {float(s.mean_ratio):.4f}, unsupported {s.unsupported}")
with warnings.catch_warnings(record=True) as w:
    warnings.simplefilter("always")
    CausalStudy(f, design=L.design()).estimate(MTP([Shift(0.5, cap=None)]), **L.learners(), random_state=4,
                                              ratio="density", density_bins=20)
print("   warnings on that fit:", sorted({f"{x.category.__name__}: {str(x.message)[:140]}" for x in w}))
