"""G5(a): peak RSS of the plug-in learned rule with and without an intermediate held at a level, n=100k, p=100 floats."""
import sys, resource, warnings; warnings.simplefilter("ignore")
from base import *
from sklearn.linear_model import LogisticRegression
from sklearn.base import BaseEstimator, ClassifierMixin
class L5(ClassifierMixin, BaseEstimator):
    """logistic on the first 5 columns, as the harness L0."""
    def fit(self, X, y, sample_weight=None):
        X = np.asarray(X)[:, :5]; self.m_ = LogisticRegression(max_iter=300).fit(X, y, sample_weight=sample_weight); self.classes_ = self.m_.classes_; return self
    def predict_proba(self, X): return self.m_.predict_proba(np.asarray(X)[:, :5])
case = sys.argv[1]
n, p = 100_000, 100; rng = np.random.default_rng(0)
X = rng.normal(size=(n, p)); cols = [f"x{j:03d}" for j in range(p)]
df = pd.DataFrame(X, columns=cols); A = rng.binomial(1, expit(0.3*X[:, 0])); Z = rng.binomial(1, expit(0.5*A + 0.2*X[:, 1]))
df["A"] = A.astype(float); df["Z"] = Z.astype(float); df["Y"] = rng.binomial(1, expit(0.3*X[:, 2] + A*X[:, 0] + 0.3*Z)).astype(float)
base = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
m = TMLEMethod(models=ModelSpec(outcome_learner=L5(), treatment_learner=L5(), intermediate_learner=L5()), cross_fitting=CrossFitting(n_folds=10), runtime=Runtime(random_state=1))
from cleverly import ATE
if case == "rule": CausalStudy(df, design=PointTreatment(outcome="Y", treatment="A", adjustment=cols)).estimate(LearnedRuleValue(), method=m)
if case == "rule_z": CausalStudy(df, design=PointTreatment(outcome="Y", treatment="A", adjustment=cols, intermediate="Z")).estimate(LearnedRuleValue(intermediate=1.0), method=m)
if case == "ate": CausalStudy(df, design=PointTreatment(outcome="Y", treatment="A", adjustment=cols)).estimate(ATE(), method=m)
peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
print(case, "peak above data MB", round((peak - base)/1024), "designs", round((peak - base)*1024/(n*(p+1)*8), 2))
