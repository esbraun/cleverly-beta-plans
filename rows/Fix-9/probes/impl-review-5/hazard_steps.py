"""hazard-mtp's correct classifier (RatioLogistic, unpenalised) under rule (a): does a step column
reach it, and does the fit record unexpected warnings?"""
import warnings
import numpy as np
import cleverly.learners.density_ratio as dr
from tests.studies import canonical_hazard_mtp as study
seen = []
real = dr.fit_learner
def fit(learner, design, *a, **k):
    if type(learner).__name__ == "RatioLogistic":
        seen.append(np.asarray(design, float).shape)
    return real(learner, design, *a, **k)
dr.fit_learner = fit
for label in ("gaussian_classifier", "vector"):
    for r in range(3):
        seen.clear()
        frame, _ = study.draw_scenario(label, 2000, r)
        _, record = study.fit_recorded(label, frame, configuration="both_correct")
        print(label, r, "design shapes", sorted(set(seen)), "unexpected", record.unexpected_warnings, "converged", record.converged, flush=True)
