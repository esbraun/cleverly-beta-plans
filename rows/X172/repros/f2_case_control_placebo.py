"""X172-F2 repro: the placebo on a case-control (design I) fit keeps the treatment-outcome link."""
import warnings, numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
from cleverly import ATE, CaseControl, CausalStudy, PointTreatment
from cleverly.datasets import make_binary_outcome
warnings.simplefilter("ignore")
population, _ = make_binary_outcome(n=2000, seed=6)          # the user-guide example (data-design.md)
prevalence = float(population["Y"].mean())
sample = pd.concat([population[population.Y == 1].sample(frac=0.3, random_state=6),
                    population[population.Y == 0].sample(frac=0.6, random_state=6)], ignore_index=True)
fit = CausalStudy(sample, design=PointTreatment(outcome="Y", treatment="A", adjustment=("W1", "W2", "W3"),
                  case_control=CaseControl(prevalence=prevalence))).estimate(
    ATE(), outcome_learner=LogisticRegression(max_iter=1000), treatment_learner=LogisticRegression(max_iter=1000),
    cross_fit=False, random_state=0)
placebo = fit.diagnostics.refute(tests=("placebo",), random_state=1)["placebo"]
print("fit ate", round(fit["ate"].psi, 4), "| placebo mean", round(float(np.mean(placebo.values)), 4), "t", round(placebo.statistic, 1))
# -> fit ate 0.2015 | placebo mean 0.2523 t 106.6  (an unrestricted permutation of A gives about 0)
