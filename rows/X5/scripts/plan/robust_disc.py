import sys, numpy as np, itertools, pop, disc
disc.NW = int(sys.argv[1]) if len(sys.argv) > 1 else 3
P, b = disc.tables(20261129)
L = disc.law_from(P, b)
blocks = [(1, 1), (1, 0), (0, 0)]; deltas = [0.5, 2.0]
th = np.array([disc.theta_static(P, b, *k) for k in blocks])
ten = {"theta10": disc.theta_ipsi(P, b, 1.0, 1)}
for d in deltas:
    ten[f"theta1d[{d}]"] = disc.theta_ipsi(P, b, d, 1); ten[f"theta2d[{d}]"] = disc.theta_ipsi(P, b, d, 2)
wrong = disc.perturbed(L, 7)
names = "gqhrb"
cells = [()] + [(k,) for k in names + "p"] + list(itertools.combinations(names + "p", 2))
zero = {k: 0.0 for k in ten}
key = {"g": "G", "q": "Q", "h": "H", "r": "R", "b": "B"}
print("cell      static one-step max|.|  static TMLE max|.|   ipsi one-step max|.|  ipsi TMLE max|.|  (over blocks)")
for c in cells:
    nu = {k: v.copy() for k, v in L.truth.items()}
    for x in c:
        if x in key: nu[key[x]] = wrong[key[x]]
    pw_ = "p" in c
    Ds = pop.static_eif(L, nu, blocks, np.zeros(3), pwrong=pw_)
    os_s = max(abs(pop.onestep_bias(L, nu, *Ds[k]) - th[k]) for k in range(3))
    tm_s = np.max(np.abs(pop.static_fit(L, nu, blocks, pwrong=pw_) - th))
    Di = pop.ipsi_eif(L, nu, deltas, zero, pwrong=pw_)
    os_i = max(abs(pop.onestep_bias(L, nu, *Di[k]) - ten[k]) for k in ten)
    est = pop.ipsi_fit(L, nu, deltas, pwrong=pw_)
    tm_i = max(abs(est[k] - ten[k]) for k in ten)
    print(f"{'+'.join(c) or 'none':8s}  {os_s:12.2e}  {tm_s:12.2e}   {os_i:12.2e}  {tm_i:12.2e}   it={est['_iter']} sc={est['_score']:.0e}")
