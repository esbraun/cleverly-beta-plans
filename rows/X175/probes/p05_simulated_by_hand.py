"""P05: simulated_confounding cells by hand (binary treatment, Gaussian outcome), zero cell, refit count,
calibration rows, determinism, and frame/global-state hygiene."""
import numpy as np, pandas as pd, warnings
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly import ATE, CausalStudy, PointTreatment
from cleverly.sensitivity import ConfounderStrengthGrid
from cleverly.sensitivity.simulated_confounding import _draw_latent, _latent_child_seed, _flip_mask
from _common import guide_fit, ADJ

COUNT = {"fit": 0}
class CReg(LinearRegression):
    def fit(self, X, y, sample_weight=None):
        COUNT["fit"] += 1; return super().fit(X, y, sample_weight=sample_weight)

frame, study, fit = guide_fit(outcome_learner=CReg())
psi = fit["ate"].psi
grid = ConfounderStrengthGrid(treatment=(0.0, 0.05, 0.10), outcome=(0.0, 0.25, 0.50))
COUNT["fit"] = 0
s = fit.sensitivity.simulated_confounding(grid=grid, random_state=1)
print("outcome-learner fits for 9-cell grid:", COUNT["fit"], "(8 refits expected; 1 per nonzero cell)")
cells = {(c.treatment_strength, c.outcome_strength): c for c in s.cells}
print("zero cell estimate == psi exactly:", cells[(0.0, 0.0)].estimate == psi)
n = len(frame)
latent = _draw_latent(n, _latent_child_seed(1), None, "row", None)
A = frame["A"].to_numpy().astype(float); Y = frame["Y"].to_numpy()
for (ts, os_) in [(0.05, 0.25), (0.10, 0.0), (0.0, 0.5)]:
    mask = _flip_mask(latent, ts)
    df = frame.copy(); df["A"] = np.where(mask, 1 - A, A).astype(int); df["Y"] = Y - os_ * latent
    hand = CausalStudy(df, design=PointTreatment(outcome="Y", treatment="A", adjustment=ADJ)).estimate(
        ATE(), outcome_learner=LinearRegression(), treatment_learner=LogisticRegression(max_iter=1000), cross_fit=False, random_state=1)["ate"].psi
    c = cells[(ts, os_)]
    assoc = np.corrcoef(latent, df["A"])[0, 1]
    print(f"cell ({ts},{os_}): lib {c.estimate:.12f} hand {hand:.12f} equal={np.isclose(c.estimate, hand, rtol=1e-12)}; flipped share {mask.mean():.4f}; assoc lib {c.induced_treatment_association:.6f} hand {assoc:.6f}")
# calibration by hand (doc: treatment axis = share of rows whose predicted treatment changes when covariate set to its average; outcome = change per SD)
s2 = fit.sensitivity.simulated_confounding(grid=grid, benchmark_covariates=("W1", "W2"), random_state=1)
print(s2.calibration_frame().to_string())
W = frame[list(ADJ)].to_numpy()
lr = LogisticRegression(max_iter=1000).fit(W, A)
for j, name in enumerate(ADJ[:2]):
    Wm = W.copy(); Wm[:, j] = W[:, j].mean()
    ch = np.mean(lr.predict(W) != lr.predict(Wm))
    ols = LinearRegression().fit(np.column_stack([A, W]), Y)
    print(f"hand {name}: treatment share-changed (in-sample logistic, mean-set) {ch:.4f}; outcome coef*sd {ols.coef_[1+j]*W[:, j].std():.4f} (ddof1 {ols.coef_[1+j]*W[:, j].std(ddof=1):.4f})")
# determinism and seeds
s3 = fit.sensitivity.simulated_confounding(grid=grid, random_state=1)
print("repeat bit for bit:", [c.estimate for c in s3.cells] == [c.estimate for c in s.cells])
s4 = fit.sensitivity.simulated_confounding(grid=grid)
print("random_state None == fit seed:", [c.estimate for c in s4.cells] == [c.estimate for c in s.cells])
s5 = fit.sensitivity.simulated_confounding(grid=grid, random_state=2)
print("other seed differs:", [c.estimate for c in s5.cells] != [c.estimate for c in s.cells])
from cleverly.sensitivity import simulated_confounding as sc_fn
s6 = sc_fn(fit, grid=grid, random_state=1)
print("module function == facade:", [c.estimate for c in s6.cells] == [c.estimate for c in s.cells])
print(s.to_frame().columns.tolist())
print("frame unchanged:", frame.equals(guide_fit()[0]))
# grid validation
for bad in [dict(treatment=(0.05,), outcome=(0.0,)), dict(treatment=(0.0, 0.6), outcome=(0.0,)), dict(treatment=(0.0, -0.1), outcome=(0.0,)), dict(treatment=(0.0, float("nan")), outcome=(0.0,)), dict(treatment=(0.0, 0.1, 0.1), outcome=(0.0,))]:
    try:
        g = ConfounderStrengthGrid(**bad); r = fit.sensitivity.simulated_confounding(grid=g, random_state=1)
        print(bad, "->", len(r.cells), "cells", [ (c.treatment_strength, c.failure.error_type if c.failure else None) for c in r.cells])
    except Exception as ex:
        print(bad, "->", type(ex).__name__, str(ex)[:200])
