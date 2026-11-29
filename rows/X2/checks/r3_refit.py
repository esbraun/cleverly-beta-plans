# Rev-3 plan-time measurement of route (R) (review N2): the S1 law (alpha=2, sigma_c=1.2,
# gamma=0.8, beta=1), in-sample TMLE with config A's learners (LinearRegression per arm,
# default penalized LogisticRegression), refitted once per replicate weight column with the
# replicate weights in place of the full-sample weights (zeros kept as rows), as 3.4 specifies.
# Per draw it records the full estimate, the (L) stratified variance, and for BRR (R=L+1 rows of
# hadamard), Fay (rho=0.5, same matrix) and JKn (R=2L, rscale 1/2) the (R) variance and the count
# of withheld refits (raised, or a parameter status that refit_withheld flags).
# Run from the cleverly-tmle checkout:
#   python r3_refit.py run CELL SEED N OUT.npy     (CELL: A15, or A31m with W1 left out of Q)
#   python r3_refit.py sum OUT1.npy OUT2.npy ...
import sys, warnings; warnings.filterwarnings("ignore")
import numpy as np
if sys.argv[1] == "sum":
    a = np.vstack([np.load(f) for f in sys.argv[2:]]); sd = a[:, 0].std(ddof=1)
    print(f"draws {len(a)}  bias/SD {(a[:,0].mean()-1)/sd:.3f}  SD {sd:.4f}")
    print(f"(L) BRR SE/SD {np.sqrt(a[:,1]).mean()/sd:.3f}")
    for k, name in enumerate(("BRR", "Fay", "JKn")):
        v = a[:, 2+2*k]; f = a[:, 3+2*k]; ok = f == 0
        print(f"(R) {name}: SE/SD {np.sqrt(v[ok]).mean()/sd:.3f}  draws with a withheld refit {int((~ok).sum())}"
              f"  withheld refits {int(f.sum())}")
    sys.exit()
from scipy.special import expit
from scipy.linalg import hadamard
from sklearn.linear_model import LogisticRegression, LinearRegression
from sklearn.pipeline import make_pipeline
from sklearn.compose import ColumnTransformer
from cleverly.data.causal_data import CausalData
from cleverly.estimators.tmle import TMLE
from cleverly.inference.cluster_jackknife import refit_withheld
cell, seed, N, out = sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
L = 15 if cell == "A15" else 31; mis = cell.endswith("m"); M = 200; m = 20
rng = np.random.default_rng(seed); J = 2 * L; R = 16 if L == 15 else 32
Hm = hadamard(R)[:, 1:L+1]
def draw():
    Z = np.linspace(-1.5, 1.5, L); rows = []
    for h in range(L):
        for j in range(2):
            c = rng.normal(0, 1.2); W1 = c + rng.normal(size=M); W2 = rng.normal(size=M); W3 = rng.binomial(1, .5, M)
            g = expit(-0.2 + 0.5*W1 - 0.4*W2 + 0.3*W3 + 0.3*Z[h]); A = rng.binomial(1, g)
            Y = 2*Z[h] + (1 + 2.0*Z[h] + W1)*A + W1 + 0.5*W2 + 0.5*W3 + rng.normal(size=M)
            p = np.exp(0.8*W1); p /= p.sum(); idx = rng.choice(M, size=m, p=p)
            rows.append(np.column_stack([np.full(m, 2*h+j), 0.5/(m*p[idx]), W1[idx], W2[idx], W3[idx], np.full(m, Z[h]), A[idx], Y[idx]]))
    return np.vstack(rows)
def fit(X, w):
    W = X[:, 2:6]; A = X[:, 6].astype(int); Y = X[:, 7]
    q = make_pipeline(ColumnTransformer([("k", "passthrough", [1, 2, 3])]), LinearRegression()) if mis else LinearRegression()
    try:
        r = TMLE(outcome_learner=q, treatment_learner=LogisticRegression(max_iter=1000), cross_fit=False,
                 outcome_by_arm=True).fit(CausalData.from_arrays(Y, A, W, weights=w)).single()
    except Exception:
        return None, None
    e = r.estimates["ate"]
    return (None if refit_withheld(e.inference) else e.psi), e
res = []
for _ in range(N):
    X = draw(); psu = X[:, 0].astype(int); w = X[:, 1]
    psi0, e = fit(X, w); ic = np.asarray(e.influence_curve); n = len(ic); T = np.bincount(psu, ic)
    row = [psi0, np.sum((T[0::2]-T[1::2])**2)/n**2]
    for kind in ("BRR", "Fay", "JKn"):
        if kind == "JKn":
            mult = []
            for g in range(J):
                mm = np.ones(J); mm[g] = 0; mm[g ^ 1] = 2; mult.append(mm[psu])
            scale = 1.0; rs = 0.5
        else:
            eps = 1.0 if kind == "BRR" else 0.5
            mult = []
            for r in range(R):
                mm = np.empty(J); mm[0::2] = 1 + eps*Hm[r]; mm[1::2] = 1 - eps*Hm[r]; mult.append(mm[psu])
            scale = 1/(R*eps**2); rs = 1.0
        th = [fit(X, w*mm)[0] for mm in mult]; fails = sum(t is None for t in th)
        v = np.nan if fails else scale*rs*np.sum((np.array(th)-psi0)**2)
        row += [v, fails]
    res.append(row)
np.save(out, np.array(res, dtype=float))
