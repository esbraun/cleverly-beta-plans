import numpy as np, time
from vi_law2 import Law, oracle, propensity_quantiles
b = 10
STRONG = 0.6
def pair_terms(pairs, v):
    J = np.zeros((b, b)); a = np.zeros(b)
    for i, k in pairs:
        J[i, k] = J[k, i] = v; a[i] -= v / 2; a[k] -= v / 2
    return J, a
def laws():
    zero = np.zeros(b); Z0 = np.zeros((b, b))
    strong = np.array([STRONG] * 3 + [-STRONG] + [0] * 6)
    P5 = [(0, 1), (2, 3), (4, 5), (6, 7), (8, 9)]
    L = {}
    L["independent_null"] = Law("independent_null", b, zero, 0.0, Z0, zero)
    L["independent_mixed"] = Law("independent_mixed", b, strong, 0.35, Z0, zero)
    J, a = pair_terms(P5, 3.0)
    L["negative_pairs_null"] = Law("negative_pairs_null", b, zero, 0.0, J, zero, a=a)
    J, a = pair_terms(P5, -3.0)
    L["positive_pairs_null"] = Law("positive_pairs_null", b, zero, 0.0, J, zero, a=a)
    # signals X1..X4 independent; nulls X5..X10 in pairs (J=3) and each tied to a signal (1.5)
    J, a = pair_terms([(4, 5), (6, 7), (8, 9)], 3.0)
    J2, a2 = pair_terms([(0, 4), (1, 6), (2, 8), (3, 9)], 1.5)
    K = np.zeros(b); K[0] = 0.6
    L["nulls_beside_signals"] = Law("nulls_beside_signals", b, strong, 0.0, J + J2, K, a=a + a2)
    return L
if __name__ == "__main__":
    import sys
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 2000
    for name, law in laws().items():
        psi, cov, _ = law.exact()
        mu, R, out = oracle(psi, cov, n, draws=400_000)
        off = R[~np.eye(len(R), dtype=bool)]
        print(f"== {name} prop q(0,.001,.01)={np.round(propensity_quantiles(law),3).tolist()} corr [{off.min():.2f},{off.max():.2f}]")
        print("   psi", np.round(psi, 4).tolist())
        print("   sd ", np.round(np.sqrt(np.diag(cov)), 3).tolist())
        print("   mu ", np.round(mu, 2).tolist())
        for k, v in out.items():
            print("  ", k, {kk: (round(float(vv), 4) if not isinstance(vv, list) else vv) for kk, vv in v.items()})
