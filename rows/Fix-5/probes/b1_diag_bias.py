"""Why is the change-of-measure diagonal biased up on law P tau5?  One LTMLE fit per n; comdiag under several
variance learners against the empirical diagonal."""
import sys, warnings, numpy as np
warnings.simplefilter("ignore")
from sklearn.ensemble import HistGradientBoostingRegressor
import comvar
from tests.studies import canonical_mtp_pricing as P, mtp_pricing_common as C
def make(depth, iters, leaf, lr=0.1):
    return lambda loss: HistGradientBoostingRegressor(loss=loss, max_depth=depth, learning_rate=lr, max_iter=iters,
        min_samples_leaf=leaf, l2_regularization=1.0, early_stopping=False, random_state=0)
n = int(sys.argv[1]); seed = int(sys.argv[2])
frame = C.sample(n, seed, 5)
res = P.fit(frame, 5, ("natural_prices", "price_down"), estimator="ltmle", alpha=P.PRIMARY_ALPHA)
fd = res.fits["price_down"]
X, Xd, mean, l = comvar.pricing_designs(frame)
rd = [C.ratio("price_down", Xd[t][:, 0], mean[t], l[t]) for t in range(5)]
ed, bd = comvar.pieces(fd); om = [s.clever for s in fd.steps]
emp_terms = [np.mean((o * x)**2) for o, x in zip(om, ed)]
print(f"n={n} seed={seed} empdiag {sum(emp_terms):.3f} per node {[round(v,3) for v in emp_terms]}")
for label, f in (("d3 i60 l50", make(3, 60, 50)), ("d5 i200 l20", make(5, 200, 20)), ("d2 i30 l200", make(2, 30, 200))):
    comvar.hgb = f
    # per-node: run the recursion with only node k's target, to see which node is biased
    per = []
    for k in range(5):
        tg = [np.full(n, 1e-12) for _ in range(5)]; tg[k] = ed[k]**2
        per.append(comvar.recursion(X, Xd, tg, rd, 2))
    print(f"  {label}: comdiag {sum(per):.3f} per node {[round(v,3) for v in per]}", flush=True)
