"""celer 0.7.4 logreg path. celer has NO sample_weight and (for logreg) no intercept, so this
benchmark is only possible for unit weights, and the intercept is an extra all-ones column with
per-feature penalty weight 1e-10 (celer rejects 0).  Loss is a SUM, so alpha = n * lambda (unit weights).
usage: bench_celer.py n p tol [use_PN]"""
import sys
from survey_common import *
add_path("celer")
import celer
n, p = int(sys.argv[1]), int(sys.argv[2]); tol = float(sys.argv[3]); pn = len(sys.argv) > 4 and sys.argv[4] == "1"
d = setup(n, p)
nn = d.z.shape[0]
X = np.asfortranarray(np.column_stack([d.z, np.ones(nn)]))
ys = 2.0 * d.t - 1.0
pen = np.ones(X.shape[1]); pen[-1] = 1e-10  # celer rejects 0; this penalizes the intercept at lambda*1e-10
alphas = nn * d.lams
s = time.perf_counter()
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    al, coefs, gaps = celer.celer_path(X, ys, "logreg", alphas=alphas, tol=tol, weights=pen,
                                       max_iter=200, max_epochs=100000, use_PN=pn)
tg = time.perf_counter() - s
print("coefs shape", coefs.shape, "alphas match", np.allclose(al, alphas), "gaps max", np.max(gaps))
co = coefs[:, :-1, :] if coefs.ndim == 3 else coefs[:-1]
# celer returns (n_features, n_alphas) for logreg
c = coefs.reshape(X.shape[1], -1)
report(f"celer tol={tol:g} PN={pn}", d, tg, c[-1, :], c[:-1, :].T)
