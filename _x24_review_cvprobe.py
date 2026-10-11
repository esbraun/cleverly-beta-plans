"""X24 review probe: fold-centred cv_evaluation variance at one cluster per fold."""
import numpy as np, warnings
import cleverly
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly.estimators.tmle import TMLE
from cleverly.datasets import make_clustered
print(cleverly.__file__)
warnings.simplefilter("ignore")
rows = []
for J, V in ((6, 3), (12, 6), (12, 3), (12, 2), (40, 5), (40, 2)):
    ratios = []
    for seed in range(40):
        frame, truth = make_clustered(n=J * 30, seed=seed, cluster_size=30, family="binomial")
        common = dict(outcome_learner=LogisticRegression(C=1e6, max_iter=1000), treatment_learner=LogisticRegression(),
                      n_folds=V, random_state=seed, estimands=("ey0", "ey1", "ate"))
        kw = dict(outcome="Y", treatment="A", covariates=["W1", "W2"], id="cluster")
        stacked = TMLE(**common).fit(frame, **kw)
        folded = TMLE(cv_evaluation=True, **common).fit(frame, **kw)
        ratios.append(folded.single()["ate"].plugin_std_error / stacked.single()["ate"].plugin_std_error)
    print(J, V, "median fold/stacked se ratio", round(float(np.median(ratios)), 3))
