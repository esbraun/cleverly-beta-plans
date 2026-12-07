"""X178 probe 8: exact hand computations of the single checks on a cross-fitted point fit.

(a) score_check's influence-curve row equals |mean of the reported curve|;
(b) influence(): Kish count, skewness, kurtosis, relative SD of the variance estimate from the curve;
(c) nuisance_models() propensity calibration slope and SE: our own out-of-fold logistic predictions
    refitted on the fit's fold assignment, then an unpenalized logistic regression with one
    intercept per fold (sandwich SE by hand); AUC, Brier, log loss by hand.
"""
import warnings; warnings.simplefilter("ignore")
import numpy as np
from scipy.special import logit, expit
from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.metrics import roc_auc_score
from cleverly import ATE, CausalStudy, PointTreatment
from cleverly.datasets import make_linear_ate
from cleverly.validation import score_check

frame, _ = make_linear_ate(n=3000, seed=7)
X = frame[["W1", "W2", "W3", "W4"]].to_numpy(); A = frame["A"].to_numpy().astype(float)
st = CausalStudy(frame, design=PointTreatment(outcome="Y", treatment="A", adjustment=("W1", "W2", "W3", "W4")))
# a cross-fitted continuous outcome needs q_bounds; use the observed range declared as support
lo, hi = float(frame["Y"].min()) - 1, float(frame["Y"].max()) + 1
r = st.identify(ATE()).estimate(outcome_learner=LinearRegression(), treatment_learner=LogisticRegression(penalty=None, max_iter=5000),
                                q_bounds=(lo, hi), random_state=0)
est = r.estimates["ate"]
sc = score_check(r)
row = [x for x in sc.rows if x.name == "ate"][0]
ic = np.asarray(est.influence_curve, dtype=float)
print("(a) score row", row.score, "| mean IC |", abs(ic.mean()), "equal:", np.isclose(row.score, abs(ic.mean()), rtol=1e-9, atol=1e-18))

inf = r.diagnostics.influence()
irow = inf.rows[0] if hasattr(inf, "rows") else list(inf)[0]
d = ic - ic.mean(); n = d.size
m2, m3, m4 = (np.mean(d**k) for k in (2, 3, 4))
hand = {"kish": (d**2).sum()**2 / (d**4).sum(), "skewness": m3 / m2**1.5, "kurtosis": m4 / m2**2}
hand["variance_rel_sd"] = np.sqrt((hand["kurtosis"] - 1) / n)
print("(b)", {k: (round(v, 10), round(float(getattr(irow, k)), 10), bool(np.isclose(v, getattr(irow, k), rtol=1e-9))) for k, v in hand.items()})

folds = np.asarray(r.nuisance.folds.assignment)
oof = np.empty(n)
for f in np.unique(folds):
    m = LogisticRegression(penalty=None, max_iter=5000).fit(X[folds != f], A[folds != f])
    oof[folds == f] = m.predict_proba(X[folds == f])[:, 1]
stored = np.asarray(r.nuisance.propensity.arm(1.0))
print("(c) stored propensity equals our out-of-fold refit:", np.allclose(stored, oof, atol=1e-6), "max diff", np.max(np.abs(stored - oof)))
Z = np.column_stack([*(np.equal(folds, f).astype(float) for f in np.unique(folds)), logit(np.clip(oof, 1e-12, 1 - 1e-12))])
beta = np.zeros(Z.shape[1])
for _ in range(100):
    mu = expit(Z @ beta); W = mu * (1 - mu)
    step = np.linalg.solve(Z.T @ (Z * W[:, None]), Z.T @ (A - mu)); beta += step
    if np.max(np.abs(step)) < 1e-14: break
mu = expit(Z @ beta); B = Z.T @ (Z * (mu * (1 - mu))[:, None])
row_ = np.linalg.solve(B, np.eye(Z.shape[1])[-1]); curve = n * ((Z * (A - mu)[:, None]) @ row_)
se_hand = np.sqrt(np.mean((curve - curve.mean())**2) / n)
rep = r.diagnostics.nuisance_models()["propensity"]
print("    slope hand", beta[-1], "lib", rep.metrics["calibration_slope"], "| se hand", se_hand, "lib", rep.metrics["calibration_slope_se"])
print("    auc", roc_auc_score(A, oof), rep.metrics["auc"], "brier", np.mean((oof - A)**2), rep.metrics["brier"],
      "logloss", -np.mean(A*np.log(oof) + (1-A)*np.log(1-oof)), rep.metrics["log_loss"])
