import numpy as np
from cleverly.sensitivity._rule_bound import FOLD_NORM_FLOOR
rng = np.random.default_rng(2)
for n_v, s, lo in ((80, 0.05, 0.1), (80, 0.1, 0.1), (400, 0.05, 0.1), (400, 0.05, 0.05)):
    ref = ref_many = 0; reps = 20000
    for _ in range(reps):
        dis = rng.random(n_v) < s
        g1 = rng.uniform(lo, 1 - lo, n_v); a = rng.random(n_v) < g1
        ga = np.where(a, g1, 1 - g1)
        sc = np.where(dis, 2 * (1 / g1 + 1 / (1 - g1)) - 1 / ga**2, 0.0)
        if sc.mean() < FOLD_NORM_FLOOR:
            ref += 1; ref_many += dis.sum() >= 3
    print(f"n_v={n_v} share={s} g in ({lo},{1-lo}): P(fold below floor)={ref/reps:.3f}, of which >=3 disagreeing rows: {ref_many/max(ref,1):.2f}; true nu_v^2={s*np.mean(1/g1+1/(1-g1)):.2f}")
