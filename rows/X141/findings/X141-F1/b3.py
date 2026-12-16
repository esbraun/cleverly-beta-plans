import numpy as np, pickle
from cleverly.estimators import atmle
exec(open("fuzz.py").read().split("kinds = ")[0])
rng = np.random.default_rng(7)
for it in range(11):
    n = int(rng.integers(40, 300)); X, m, r = make("binary", n); inner = rng.integers(0, 5, n)
P = atmle._RLoss(X, m, r, 1); grid = P.grid()
for f in range(5):
    held = inner == f
    S = atmle._RLoss(X[~held], m[~held], r[~held], 1)
    q = S.usable.size; G, b = S.gram, S.linear
    print("fold", f, "rows", (~held).sum(), "q", q, "rank", np.linalg.matrix_rank(G))
    try:
        S.path(grid); print("  today ok")
    except Exception as e:
        print("  today raised", str(e)[:90])
        pickle.dump(dict(gram=G, linear=b, grid=grid), open(f"bad_fold{f}.pkl", "wb"))
        # find failing penalty: rerun warm-start-only route
        x = np.zeros(q); 
        for lam in grid:
            y = atmle._lasso(G, b, float(lam), x, None, None)
            res = atmle._optimality(G, b, float(lam), y)
            if res > S.tolerance():
                fs = atmle._feature_sign(G, b, float(lam), x)
                print(f"  warm-start route fails at lam/lmax {lam/grid[0]:.2e}: lasso {res:.2e}, FS {atmle._optimality(G,b,float(lam),fs):.2e}, |x|max {np.abs(y).max():.2e}, active {np.count_nonzero(y)}")
                break
            x = y
