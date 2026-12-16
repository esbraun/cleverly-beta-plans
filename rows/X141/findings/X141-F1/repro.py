import numpy as np, pickle
from cleverly.estimators import atmle
d = pickle.load(open(__import__("os").path.join(__import__("os").path.dirname(__file__), "bad_fold4.pkl"), "rb"))
G, b, grid = d["gram"], d["linear"], d["grid"]; q = len(b)
print("q", q, "rank", np.linalg.matrix_rank(G))
x = np.zeros(q); lm = np.abs(b).max()
orig_newton = atmle._newton
info = {}
def newton(G_, b_, lam, start):
    info["n_in"] = (np.abs(start).max(), atmle._optimality(G_, b_, lam, start), atmle._lasso_objective(G_, b_, lam, start))
    out = orig_newton(G_, b_, lam, start); info["n_out"] = (np.abs(out).max(), atmle._optimality(G_, b_, lam, out)); return out
atmle._newton = newton
for i, lam in enumerate(grid):
    info.clear(); st = [0]
    fs = atmle._feature_sign(G, b, float(lam), x, st)
    y = atmle._lasso(G, b, float(lam), x, None, None)
    res = atmle._optimality(G, b, float(lam), y); obj0 = atmle._lasso_objective(G, b, float(lam), np.zeros(q))
    if i % 10 == 0 or res > 1e-6 or np.abs(y).max() > 1e3:
        print(i, f"lam/lmax {lam/lm:.1e} FS steps {st[0]} FS |x| {np.abs(fs).max():.1e} FS kkt {atmle._optimality(G,b,float(lam),fs):.1e} FS obj {atmle._lasso_objective(G,b,float(lam),fs):.2e} (obj at 0 {obj0:.2e}) -> lasso kkt {res:.1e} |x| {np.abs(y).max():.1e} active {np.count_nonzero(y)}", {k: tuple(f'{v:.1e}' for v in vals) for k, vals in info.items()})
    if res > 1e-6: break
    x = y
