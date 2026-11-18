"""What DoseOnlyRatio sees in a hazard-mtp classifier fit, and the ratio it returns."""
import sys, warnings
warnings.simplefilter("ignore")
import numpy as np
import cleverly.learners.density_ratio as dr
from tests.studies import canonical_hazard_mtp as study
from tests.studies import hazard_mtp_law as law
seen = []
real_fit = dr.fit_learner
real_pred = dr.predict_mean
def fit(learner, design, *a, **k):
    if type(learner).__name__ == "DoseOnlyRatio":
        seen.append(np.asarray(design, float).copy())
    return real_fit(learner, design, *a, **k)
preds = []
def pred(model, X, kind):
    out = real_pred(model, X, kind)
    if type(model).__name__ == "DoseOnlyRatio":
        preds.append(np.asarray(out, float))
    return out
dr.fit_learner = fit; dr.predict_mean = pred
for scenario, fit_label in (("gaussian_classifier", "gaussian_classifier"), ("vector", "vector")):
    seen.clear(); preds.clear()
    frame, _ = study.draw_scenario(scenario, 800, 0)
    study.fit(fit_label, frame, configuration="outcome_correct")
    d = seen[0]
    print(fit_label, "design shape", d.shape, "first row", np.round(d[0], 3))
    print("  last column equals a history column copy across the stacked halves:",
          np.array_equal(d[: d.shape[0] // 2, -1], d[d.shape[0] // 2 :, -1]))
    u = np.concatenate(preds)
    print("  predicted u range", float(u.min()), float(u.max()), "ratio range", float((u / (1 - u)).min()), float((u / (1 - u)).max()))
