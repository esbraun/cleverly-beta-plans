"""Rev 2 budget projections (CPU-h) for S-l1, S-l2, S-l3 at the planning R."""
R = 10_000
h = lambda s: s / 3600
# S-l1
cost = dict(ins=0.012, stk=0.025, fold=0.027, dr=0.77)
binary, three, dose = 7, 2, 2
eq_binary, eq_three, eq_dose = 4, 1, 1
c9, c7 = 9, 7
parts = {
 "in-sample": (2 * c9 * binary * 11 + 2 * c9 * three * 1 + 1 * c9 * dose * 4) * cost["ins"],
 "stacked": (2 * c9 * binary * 11 + 2 * c9 * three * 1 + 1 * c9 * dose * 4) * cost["stk"] + 2 * c9 * 3 * 11 * cost["stk"],
 "fold": (2 * c7 * eq_binary * 6 + 2 * c7 * eq_three * 1 + 1 * c7 * eq_dose * 4) * cost["fold"],
 "drtmle": (1 * c7 * binary * 4 + 1 * c7 * three * 1) * cost["dr"],
}
tot = 0
for k, v in parts.items():
    print("S-l1", k, round(h(v * R), 1)); tot += h(v * R)
print("S-l1 property", round(tot, 1), "pilot (400 draws, 5 counts)", round(tot * 400 / R * 5 / 8.5, 1))
# S-l2: node-regimen units over designs
units_cat = 252 + 64          # rev 1 units plus one stochastic regimen per design
units_cont = 2 * (1 + 2) * 3  # two regimens (policy, natural), 1 + 2 nodes, density route about 3x
units = units_cat + units_cont
est = 1.15
xf, ins = units * 0.012 * (1 + est), units * 0.0063 * (1 + est)
l2x, l2i = h(xf * 19 * 2 * R), h(ins * 17 * 2 * R)
print("S-l2 units", units, "s/draw", round(xf, 2), round(ins, 2), "CPU-h", round(l2x), round(l2i), "sum", round(l2x + l2i), "pilot", round(h((xf + ins) * 7 * 2 * 400)))
# S-l3: three links, MSM fit about the plain fit's cost (m9), categorical designs, regimens incl. stochastic
mx, mi = 3 * units_cat * 0.012 * (1 + est), 3 * units_cat * 0.0063 * (1 + est)
l3x, l3i = h(mx * 19 * 2 * R), h(mi * 17 * 2 * R)
print("S-l3 s/draw", round(mx, 1), round(mi, 1), "CPU-h", round(l3x), round(l3i), "sum", round(l3x + l3i), "pilot", round(h((mx + mi) * 7 * 2 * 400)))
