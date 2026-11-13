"""Per-fit seconds at the twin sizes, one core: law P tau5 at 43,600 and 118,000 (exact ratio, two plans),
law B p4 at 104,400 on the classifier route with an exact-ratio classifier (scratch OracleRatioB), and the
change-of-measure variance on each fit."""
import time, warnings, numpy as np
warnings.simplefilter("ignore")
from sklearn.base import BaseEstimator
import comvar
from tests.studies import canonical_mtp_pricing as P, mtp_pricing_common as C
from tests.studies import canonical_mtp_boundaries as S, mtp_boundaries_common as B

class OracleRatioB(BaseEstimator):
    def fit(self, X, y, sample_weight=None):
        x = np.asarray(X, float); lab = np.asarray(y, float)
        nat, asg = x[lab == 0], x[lab == 1]
        self.node_ = 1 if x.shape[1] == 3 else 2
        u = B.upper(nat[:, 2])
        self.plan_ = "natural" if np.allclose(nat[:, 0], asg[:, 0]) else "p4"
        self.classes_ = np.array([0.0, 1.0]); return self
    def predict_proba(self, X):
        x = np.asarray(X, float); a = x[:, 0]
        if self.node_ == 1:
            w1, w2 = x[:, 1], x[:, 2]; mean = B.mean1(w1, w2)
        else:
            w1, w2, a1, l2 = x[:, 1], x[:, 2], x[:, 3], x[:, 4]; mean = B.mean2(w1, w2, a1, l2)
        r = B.node_ratio(self.plan_, self.node_, a, mean, B.upper(w2)) if self.plan_ != "natural" else np.ones_like(a)
        u = r / (1 + r); return np.column_stack([1 - u, u])

for n in (43_600, 118_000):
    frame = C.sample(n, 123, 5)
    for est in ("ltmle", "sdr"):
        t0 = time.time()
        res = P.fit(frame, 5, ("natural_prices", "price_down"), estimator=est, alpha=P.PRIMARY_ALPHA if est == "ltmle" else None)
        t1 = time.time()
        X, Xd, mean, l = comvar.pricing_designs(frame)
        rd = [C.ratio("price_down", Xd[t][:, 0], mean[t], l[t]) for t in range(5)]
        comvar.se_pair(res.fits["price_down"], res.fits["natural_prices"], X, Xd, rd)
        print(f"lawP tau5 n={n} {est}: fit {t1-t0:.1f}s  com-variance {time.time()-t1:.1f}s", flush=True)
n = 104_400
frame = B.sample_b(n, 321)
for est in ("ltmle", "sdr"):
    t0 = time.time()
    pseudo = B.UnitRangePseudo() if est == "sdr" else None
    try:
        res = S.fit(frame, "B", (S.REFERENCE, "p4"), estimator=est, outcome="correct", pseudo_learner=pseudo,
                    ratio="classifier", treatment_learner=OracleRatioB())
    except Exception as exc:
        print("lawB fit failed", type(exc).__name__, str(exc)[:300]); continue
    t1 = time.time()
    X, Xd, means, u = comvar.lawb_designs(frame)
    fd = res.fits["p4"]
    r_obs = [B.node_ratio("p4", t + 1, X[t][:, 0], means[t], u) for t in range(2)]
    chk = max(float(np.max(np.abs(r_obs[t] - fd.node_ratio[:, t]))) for t in range(2))
    rd = [B.node_ratio("p4", t + 1, Xd[t][:, 0], means[t], u) for t in range(2)]
    comvar.se_pair(fd, res.fits["natural"], X, Xd, rd)
    print(f"lawB p4 n={n} {est}: fit {t1-t0:.1f}s  com-variance {time.time()-t1:.1f}s  ratio check {chk:.2e}", flush=True)
