"""B1 probe: is the |Z| vector of each law MTP2 (Karlin-Rinott sign balance on R^-1), on the
full vector and on the null sub-vector, and can the law family produce a frustrated (not
sign-balanceable) structure with a usable correlation?"""
import itertools, numpy as np
from vi_law2 import Law, oracle
from design_calc import laws, pair_terms, b

def balanceable(R):
    P = np.linalg.inv(R); m = len(P)
    # need signs s with s_i s_j P_ij <= 0 off the diagonal (|tol| ignored)
    for s in itertools.product((1, -1), repeat=m - 1):
        s = np.array((1,) + s)
        M = np.outer(s, s) * P
        if np.all(M[~np.eye(m, dtype=bool)] <= 1e-10):
            return True
    return False

def corr(law):
    psi, cov, _ = law.exact(); sd = np.sqrt(np.diag(cov)); return psi, cov / np.outer(sd, sd), cov

if __name__ == "__main__":
    for name, law in laws().items():
        psi, R, cov = corr(law); null = np.abs(psi) < 1e-12
        print(f"{name:22s} full MTP2: {balanceable(R)}  null sub-vector MTP2: {balanceable(R[np.ix_(null, null)])}")
    zero = np.zeros(b)
    for v in (2.0, 3.0, 4.0):
        # triangles (X1,X2,X3), (X4,X5,X6), (X7,X8,X9) of mutually associated candidates: all three
        # statistic correlations negative, an odd cycle, so not sign-balanceable
        J, a = pair_terms([(0, 1), (1, 2), (0, 2), (3, 4), (4, 5), (3, 5), (6, 7), (7, 8), (6, 8)], v)
        law = Law(f"triangles_{v}", b, zero, 0.0, J, zero, a=a)
        psi, R, cov = corr(law)
        _, _, out = oracle(psi, cov, 2000, draws=400_000)
        print(f"triangles J={v}: rho within {R[0,1]:.3f}, MTP2 {balanceable(R)}, oracle FDR "
              f"{out[('BH',0.05)]['FDR']:.4f} / {out[('BH',0.1)]['FDR']:.4f}")

    # mixed-sign triangles: J12 = J23 = -v (statistics positively correlated), J13 = +v
    # (negatively correlated), an odd number of negative edges in R
    for v in (2.0, 3.0):
        J = np.zeros((b, b)); a = np.zeros(b)
        for i, j, k in ((0, 1, 2), (3, 4, 5), (6, 7, 8)):
            for p, q_, s in ((i, j, -v), (j, k, -v), (i, k, v)):
                J[p, q_] = J[q_, p] = s; a[p] -= s / 2; a[q_] -= s / 2
        law = Law(f"mixed_triangles_{v}", b, zero, 0.0, J, zero, a=a)
        psi, R, cov = corr(law)
        _, _, out = oracle(psi, cov, 2000, draws=400_000)
        print(f"mixed triangles v={v}: rho 12/23/13 {R[0,1]:.3f}/{R[1,2]:.3f}/{R[0,2]:.3f}, MTP2 "
              f"{balanceable(R)}, oracle FDR {out[('BH',0.05)]['FDR']:.4f} / {out[('BH',0.1)]['FDR']:.4f}")
