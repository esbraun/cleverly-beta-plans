"""P10: planted confounder on an uncensored longitudinal fit through the study API; save/load and
n_jobs path agreement for the bound, benchmark and surface."""
import numpy as np, tempfile, os, warnings
warnings.simplefilter("ignore")
from sklearn.linear_model import LinearRegression, LogisticRegression
import cleverly
from cleverly import CausalStudy, LongitudinalTreatment, RegimeContrast
from cleverly.datasets import make_longitudinal
from cleverly.sensitivity import ConfounderStrengthGrid
from _common import guide_fit

lf, _ = make_longitudinal(n=800, seed=0)
lf = lf[lf[["C1", "C2"]].fillna(0).sum(axis=1) == 0].drop(columns=["C1", "C2", "L2"]).dropna().reset_index(drop=True)
st = CausalStudy(lf, design=LongitudinalTreatment(outcome="Y", treatment=["A1", "A2"], baseline=["W1", "W2"], time_varying=[[], []]))
fit = st.estimate(RegimeContrast({"always": 1, "never": 0}, reference="never"), outcome_learner=LinearRegression(), treatment_learner=LogisticRegression(max_iter=1000), random_state=3)
print(list(fit.estimates)[:5])
key = [k for k in fit.estimates if k.startswith("ate_regimen")][0]
surf = fit.sensitivity.simulated_confounding(estimand=key, grid=ConfounderStrengthGrid(treatment=(0.0, 0.1), outcome=(0.0, 0.25)), random_state=3)
print(surf.summary())
zero = [c for c in surf.cells if c.treatment_strength == 0 and c.outcome_strength == 0][0]
print("zero cell == psi:", zero.estimate == fit[key].psi)
print("bound on longitudinal:", end=" ")
try:
    fit.sensitivity.omitted_confounding(estimand=key)
except Exception as ex:
    print(type(ex).__name__, str(ex)[:150])

# save / load of a point fit, then each operation on the loaded result
_, study, pt = guide_fit()
with tempfile.TemporaryDirectory() as d:
    path = os.path.join(d, "fit.cleverly")
    pt.save(path)
    loaded = cleverly.load(path)
    for name, call in [("bound", lambda r: r.sensitivity.omitted_confounding(cf_y=0.05, cf_d=0.05).lower),
                       ("benchmark", lambda r: r.sensitivity.benchmark(covariates=("W1",), random_state=1).cf_y),
                       ("simulated", lambda r: [c.estimate for c in r.sensitivity.simulated_confounding(grid=ConfounderStrengthGrid(treatment=(0.0, 0.1), outcome=(0.0, 0.25)), random_state=1).cells])]:
        try:
            print("save/load", name, call(pt) == call(loaded))
        except Exception as ex:
            print("save/load", name, type(ex).__name__, str(ex)[:200])
# n_jobs agreement on a cross-fitted fit
from sklearn.linear_model import LinearRegression as LR
cf1 = study.estimate(cleverly.ATE(), outcome_learner=LR(), treatment_learner=LogisticRegression(max_iter=1000), q_bounds=(-10, 10), random_state=1, n_jobs=1)
cf4 = study.estimate(cleverly.ATE(), outcome_learner=LR(), treatment_learner=LogisticRegression(max_iter=1000), q_bounds=(-10, 10), random_state=1, n_jobs=4)
g = ConfounderStrengthGrid(treatment=(0.0, 0.1), outcome=(0.0, 0.25))
print("n_jobs 1 vs 4: bound", cf1.sensitivity.omitted_confounding().lower == cf4.sensitivity.omitted_confounding().lower,
      " benchmark", cf1.sensitivity.benchmark(covariates=("W2",)).to_dict() == cf4.sensitivity.benchmark(covariates=("W2",)).to_dict(),
      " surface", [c.estimate for c in cf1.sensitivity.simulated_confounding(grid=g).cells] == [c.estimate for c in cf4.sensitivity.simulated_confounding(grid=g).cells])
