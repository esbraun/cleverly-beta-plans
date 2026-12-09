"""Group A truth check by plain Monte Carlo on the restated law (no library truth machinery).
Counterfactual means q1,q0 evaluated on N iid normal latents; ATT/ATC via simulated A ~ Bern(g)
(ratio estimator); rr/or by delta method.  Compare with each generator's population truth keys."""
import sys, numpy as np
sys.path.insert(0, "/home/user/cleverly-beta-plans/rows/X183/probes")
from p20_structs import specs, call_generator
N_CHUNK, N_REP = 1_000_000, 4
S = specs()
keys_all = []
worst = (0, None)
for key, sp in S.items():
    if key == "biased_population":
        continue
    _, truth = call_generator(key, 50, 0)
    rng = np.random.default_rng(2024)
    acc = []
    for _ in range(N_REP):
        w = rng.normal(size=(N_CHUNK, sp.nlat))
        zv = 0.0 if sp.inter is not None else None
        q1, q0 = sp.q(w, 1.0, zv), sp.q(w, 0.0, zv)
        a = (rng.random(N_CHUNK) < sp.g(w)).astype(float)
        acc.append(np.column_stack([q1, q0, a * (q1 - q0), a, (1 - a) * (q1 - q0), 1 - a]))
    X = np.vstack(acc); n = len(X)
    m = X.mean(0); C = np.cov(X.T) / n
    est = {"ey1": m[0], "ey0": m[1], "ate": m[0] - m[1], "att": m[2] / m[3], "atc": m[4] / m[5]}
    se = {"ey1": np.sqrt(C[0, 0]), "ey0": np.sqrt(C[1, 1]), "ate": np.sqrt(C[0, 0] + C[1, 1] - 2 * C[0, 1])}
    for k, (i, j) in {"att": (2, 3), "atc": (4, 5)}.items():
        gr = np.zeros(6); gr[i] = 1 / m[j]; gr[j] = -m[i] / m[j] ** 2
        se[k] = np.sqrt(gr @ C @ gr)
    if sp.family == "binomial":
        p1, p0 = m[0], m[1]
        est["rr"] = p1 / p0; gr = np.zeros(6); gr[0] = 1 / p0; gr[1] = -p1 / p0**2; se["rr"] = np.sqrt(gr @ C @ gr)
        o = lambda p: p / (1 - p)
        est["or"] = o(p1) / o(p0); gr = np.zeros(6); gr[0] = est["or"] / (p1 * (1 - p1)); gr[1] = -est["or"] / (p0 * (1 - p0))
        se["or"] = np.sqrt(gr @ C @ gr)
    pop = {k: v for k, v in truth.items() if not k.startswith("sample_")}
    missing = set(est) ^ set(pop)
    parts = []
    for k in est:
        if k not in pop:
            continue
        z = (pop[k] - est[k]) / se[k]
        if abs(z) > worst[0]:
            worst = (abs(z), f"{key}:{k}")
        flag = " <-- CANDIDATE" if abs(z) > 4 and abs(pop[k] - est[k]) > 1e-3 else ""
        parts.append(f"{k}: lib={pop[k]:.6f} mc={est[k]:.6f} se={se[k]:.1e} z={z:+.2f}{flag}")
    print(f"[{key}] keydiff={sorted(missing)}\n   " + "\n   ".join(parts), flush=True)
print("worst |z|:", worst)
