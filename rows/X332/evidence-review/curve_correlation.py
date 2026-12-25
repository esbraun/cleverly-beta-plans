"""The correlation of the learned value's and a known regime's curves in real fits."""
from dropped_and_repeats import *
for eff_w in (0, 1.5, 4):
    c = []
    for s in range(10):
        r = np.random.default_rng(s); n = 1000; d = law(n, s, 0.); d["Y"] = r.binomial(1, expit(eff_w*d.W1*(2*d.A-1))).astype(float)
        f = run(d, "plug", 5, outcome_learner=L(), interventions=KN)
        for k in ("all", "none"): c.append(np.corrcoef(f[V].influence_curve, f[f"ey_known_regime[{k}]"].influence_curve)[0, 1])
    print("blip", eff_w, "correlation", round(min(c), 3), round(max(c), 3))
