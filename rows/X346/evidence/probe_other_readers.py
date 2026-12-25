"""What else a result reads from the live learner: the in-sample learner class, which the fix leaves open."""
import warnings
warnings.simplefilter("ignore")
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from cleverly.estimators import TMLE
from cleverly.sensitivity.missingness import missingness_tilt
from cleverly.validation._interpretation import fit_configuration
from tests.studies import missingness_tilt_law as law
LR = lambda: LogisticRegression(max_iter=2000)
e = TMLE(estimands=("ate",), cross_fit=False, outcome_learner=RandomForestClassifier(100, min_samples_leaf=20, random_state=0), treatment_learner=LR(), missingness_learner=LR(), random_state=0)
r = e.fit(law.sample(5000, 328), outcome="Y", treatment="A", covariates=["W1", "W2"], delta="Delta").single()
for tag in ("in-sample forest", "then estimator.outcome_learner = logistic"):
    r.assessment_cache.clear()
    print(tag, "| in_sample_adaptive", fit_configuration(r, "ate").in_sample_adaptive, "| licensed", missingness_tilt(r, [1.0]).descriptive == (), "| label", r["ate"].support.label)
    e.outcome_learner = LR()
