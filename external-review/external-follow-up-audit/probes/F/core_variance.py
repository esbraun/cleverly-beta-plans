"""Arithmetic only, fixed transcript at d9b5b7793b2, no library import or fit."""
import random

random.seed(6419)
n = 2000
# In the original row order, 21 * w / g in cells (x,a) = 00,01,10,11.
cells = [(700,0,30),(300,1,70),(300,0,175),(700,1,75)]
masses = [[0,0] for _ in range(90)]
row_fourth = [0,0]
i = j = 0
for size, arm, weight in cells:
    for _ in range(size):
        # Exact integer boundary for floor(90 * (i/2000)**(4/5)).
        while (j+1)**5 * n**4 <= 90**5 * i**4:
            j += 1
        masses[j][arm] += weight**2
        row_fourth[arm] += weight**4
        i += 1
mixed = [j for j, mass in enumerate(masses) if all(mass)]
print("clusters", len(masses), "mixed", mixed, "expected nonempty")
counts = []
row_counts = []
for a in [0,1]:
    u = [m[a] for m in masses]
    num = sum(u)**2
    den = sum(v*v for v in u)
    counts.append(num/den)
    row_counts.append(num/row_fourth[a])
    print("arm", a, "cluster count", num, "/", den, "=", counts[a],
          "row count", row_counts[a])

# Independently calculate the documented allowance using the standard normal quantile.
kappa = (1.959963984540054**2 + 1)/2 if mixed else 0.
m = 1 + (2+kappa)/max(min(counts),1.01)
print("multiplier", m, "allowance", kappa)
with open("runs/F-core/check.jsonl", encoding="utf-8") as f:
    data = [line.split() for line in f if "variance observed, expected" in line]
assert len(data) == 2 and [r[0] for r in data] == ["ate","rr"]
for label, *_, actual, cv3 in data:
    v, b = float(actual), float(cv3)
    print(label, "actual", v, "base", b, "expected", b*m,
          "absolute error", abs(v-b*m), "within 1e-10", abs(v-b*m) <= 1e-10)
    for name, wrong in [("no allowance", 1+2/min(counts)),
                        ("row count", 1+(2+kappa)/min(row_counts)),
                        ("other arm", 1+(2+kappa)/max(counts))]:
        print(label, name, "control error", abs(v-b*wrong), "over 1e-10", abs(v-b*wrong)>1e-10)
