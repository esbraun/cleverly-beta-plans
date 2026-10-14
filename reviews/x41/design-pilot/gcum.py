import itertools, numpy as np
from scipy.special import expit
from tests.studies import sequential_baselines_laws as laws
def g_cumulative_minimum(law, n, seed):
    frame = law.sample(n, seed)
    v = frame["V"].to_numpy(); w = frame["W"].to_numpy()
    out = {}
    for label, arms in laws.G_PLANS.items():
        product = np.ones(n); followed = np.ones(n, dtype=bool); low = 1.0
        a_prev = np.zeros(n)
        for t in range(1, laws.G_TIMES + 1):
            l = frame[f"L{t}"].to_numpy()
            target = v if arms[t - 1] == "V" else np.full(n, float(arms[t - 1]))
            p = expit(law.treatment_logit(w, v, l, a_prev))
            g = np.where(target == 1, p, 1 - p)
            c = expit(law.retention_logit(w, l, target))
            product = product * g * c
            low = min(low, float(product[followed].min()))
            followed &= (frame[f"A{t}"].to_numpy() == target) & (frame[f"C{t}"].to_numpy() == 1)
            a_prev = target
        out[label] = low
    return out
def d2_cumulative_minimum(law):
    low = 1.0
    for l1, a1, l2 in itertools.product((0, 1), repeat=3):
        first = (law.p_a1(l1) if a1 else 1 - law.p_a1(l1)) * law.p_c1(l1, a1)
        low = min(low, first)
        for a2 in range(law.arms):
            low = min(low, first * float(law.g2(l2, a1)[a2]) * law.p_c2(l2, a2))
    return low
if __name__ == "__main__":
    print(g_cumulative_minimum(laws.G, 1_000_000, 2026144102))
    print({l.name: d2_cumulative_minimum(l) for l in (laws.D2, laws.D2S, laws.D2C)})
