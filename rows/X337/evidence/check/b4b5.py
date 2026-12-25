"""B4: a one-visit hazard near 1 through the public hazard LTMLE, today's ceiling and an unclipped one. B5: a treatment arm with no event, and a bounded node, through the public estimators. B3 for a common outcome."""
import sys, warnings, numpy as np, pandas as pd
from sklearn.base import BaseEstimator, ClassifierMixin
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly import *
from cleverly.longitudinal import LTMLE
from cleverly.estimators.tmle import TMLE
import cleverly.longitudinal.hazard as hm
import rules
from rules import plan_pair, resid_pair, expit
mode = sys.argv[1]; ex = expit
class P(ClassifierMixin, BaseEstimator):
    def __init__(self, f=None): self.f = f
    def fit(self, X, y, sample_weight=None): self.classes_ = np.array([0., 1.]); self.n_features_in_ = np.shape(X)[1]; return self
    def predict_proba(self, X): p = np.asarray(FUN[self.f](np.asarray(X, float))); return np.c_[1 - p, p]
    def predict(self, X): return (self.predict_proba(X)[:, 1] > .5) * 1.
FUN = {}
def se(e):
    try: return e.std_error
    except Exception: return float("nan")
def show(tag, res, keys):
    for k in keys:
        e = res.estimates[k] if hasattr(res, "estimates") else res[k]; s = getattr(e, "support", None); print("  ", tag, k, "psi %.6g se %.3g" % (e.psi, se(e)), "|", getattr(s, "label", s), "|", (getattr(s, "reason", "") or "")[:170])
if mode == "b4":
    n, R = int(sys.argv[2]), int(sys.argv[3]); w0 = np.clip(np.random.default_rng(0).normal(size=4 * 10**6), -3, 3); U = [float(np.log(.9995 / .0005))]
    hm.HazardInputs.bounds = property(lambda s: (-np.log(.9995 / .0005), U[0]))
    for miss in (1e-4, 3e-4):
        h = lambda w: 1 - miss * np.exp(.7 * w); FUN["h"] = lambda X: h(X[:, [j for j in range(X.shape[1]) if not np.isin(X[:, j], (0, 1)).all()][0]]); FUN["g"] = lambda X: np.full(len(X), .5); T = h(w0).mean()
        out = {}
        for nm, up in (("ceiling .9995", .9995), ("ceiling 1 - 1e-9", 1 - 1e-9)):
            Z = []
            for s in range(R):
                q = np.random.default_rng(s); w = np.clip(q.normal(size=n), -3, 3); a = (q.random(n) < ex(.6 * w)) * 1.; y = (q.random(n) < h(w)) * 1.; U[0] = float(np.log(up / (1 - up)))
                with warnings.catch_warnings():
                    warnings.simplefilter("ignore"); f = LTMLE({"t": 1, "c": 0}, reference="c", horizons=[1], survival_model="hazard", n_folds=1, outcome_learner=P("h"), treatment_learner=P("g"), simultaneous=False).fit(pd.DataFrame(dict(W=w, A=a, Y1=y)), outcome=["Y1"], treatment="A", baseline=["W"])
                e = [f.estimates[f"risk_regimen[{k} @ t=1]"] for k in "tc"]; Z.append([e[0].psi, se(e[0]), e[1].psi, se(e[1]), float(all(x.hazard.converged for x in f.fits.values()))])
            Z = np.array(Z); print(f"B4 n={n} R={R} true risk {T:.6f} {nm}: bias/SE treated {(Z[:,0].mean()-T)/Z[:,1].mean():.2f} untreated {(Z[:,2].mean()-T)/Z[:,3].mean():.2f} cover {np.mean(abs(Z[:,0]-T)<1.96*Z[:,1]):.2f} {np.mean(abs(Z[:,2]-T)<1.96*Z[:,3]):.2f} converged {Z[:,4].mean():.2f} label {e[0].support.label}", flush=True)
elif mode == "zero":
    n = 2000; q = np.random.default_rng(1); w = q.normal(size=n); a = (q.random(n) < ex(w)) * 1.; y = (q.random(n) < .2) * a; d = pd.DataFrame(dict(Y=y, A=a, W=w)); d["Y1"] = y
    for rule in ("now", "plan"):
        rules.PAIR[:] = (5e-4, 1 - 5e-4) if rule == "now" else plan_pair(y, [a == 1])
        with warnings.catch_warnings(record=True) as ws:
            warnings.simplefilter("always"); f = TMLE(outcome_learner=LogisticRegression(), treatment_learner=LogisticRegression(), n_folds=2, random_state=0).fit(d, outcome="Y", treatment="A", covariates=["W"]).single()
        print("no event in arm 0, point TMLE,", rule, "pair", rules.PAIR, "failure", {k: v.failure for k, v in f.fluctuations.items()}); show(rule, f, ["ey0", "ate"]); print("   warnings", [str(x.message)[:110] for x in ws][:3])
    rules.PAIR[:] = 5e-4, 1 - 5e-4
    for kw in (dict(survival_model="hazard"), dict()):
        f = LTMLE({"t": 1, "c": 0}, reference="c", horizons=[1], n_folds=1, outcome_learner=LogisticRegression(), treatment_learner=LogisticRegression(), simultaneous=False, **kw).fit(d, outcome=["Y1"], treatment="A", baseline=["W"]); show("LTMLE %s" % kw, f, [k for k in f.estimates if "regimen[c" in k][:1])
elif mode == "node":
    for lo in (.2, .02):
        for m1 in (.5, .21, .19) if lo == .2 else (.05, .021):
            n = 4000; q = np.random.default_rng(3); w = q.normal(size=n); a = (q.random(n) < ex(.5 * w)) * 1.; L = q.normal(size=n); a2 = (q.random(n) < .5) * 1.; y = (q.random(n) < m1) * 1.; hi = .8; z = (y - lo) / (hi - lo); g = (a == 1) & (a2 == 1); v = z[g]
            m = v.mean(); E = v.sum()**2 / (v * v).sum(); r = m / (np.sqrt(E) * max(1, np.log(E))); r2 = np.sqrt((v * v).mean() / len(v)) / max(1, np.log(E))
            print(f"bounded node ({lo}, {hi}), outcome risk {m1}, one draw: rescaled mean {m:.4f} E {E:.3g} plan's r {r:.4g}, root-mean-square form {r2:.4g}, floor min(.0005, r) {min(5e-4, r):.3g}")
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                try:
                    f = LTMLE({"t": 1, "c": 0}, reference="c", n_folds=2, random_state=0, outcome_learner=LogisticRegression(), treatment_learner=LogisticRegression(), pseudo_learner=LinearRegression(), node_bounds={2: (lo, hi)}, simultaneous=False).fit(pd.DataFrame(dict(W=w, A1=a, L=L, A2=a2, Y=y)), outcome="Y", treatment=["A1", "A2"], baseline=["W"], time_varying=[[], ["L"]]); show("today", f, ["ey_regimen[t]"])
                except Exception as e: print("   today:", type(e).__name__, str(e)[:300])
else:
    for n in (500, 5000):
        S = {k: [] for k in ("now", "tiny")}
        for s in range(100):
            q = np.random.default_rng(s); w = q.normal(size=n); a = (q.random(n) < ex(w)) * 1.; y = np.clip(5 + 1.5 * w + q.normal(size=n), 0, 10); X = np.c_[np.ones(n), w > 0, a]; b = np.linalg.lstsq(X, y, rcond=None)[0]; Q = np.c_[b[0] + b[1] * (w > 0), b[0] + b[1] * (w > 0) + b[2]]; G = LogisticRegression().fit(w[:, None], a).predict_proba(w[:, None])[:, 1]
            for k in S: z = [np.array(rules.fit(y / U, a, Q / U, G, k)) * U for U in (10, 20)]; S[k].append(abs(z[1][4] - z[0][4]) / z[0][5])
        print("common outcome, no prediction near an end, range 10 against 20, n", n, {k: ("median %.3f max %.3f SE" % (np.median(v), max(v))) for k, v in S.items()})
