"""M1: a refused design whose fit is free of the coding, and the same design with another outcome. M5: the boundary of the span test."""
from checklib import *
from singular_fold import design
from cleverly.msm import MSM
def fit(y1, add, learner):
    a = np.array([0, 0, 0, 0, 1, 1]); v = np.array([0, 0, 1, 1, 0, 0.]); y = np.array([4, 6, 4, 6, 4, 6.]) + y1 * np.array([0, 0, 1, 1, 2, 2]); r = np.random.default_rng(0)
    f = pd.DataFrame(dict(Y=np.tile(y, 50), A=np.tile(a, 50), V=np.tile(v, 50) + add, W=r.normal(size=300)))
    m = MSM(design=design, terms=("i", "a", "V", "a:V"), link="identity", design_kind="known")
    e = list(TMLE(outcome_learner=learner, treatment_learner=DummyClassifier(), cross_fit=False, simultaneous=False, msm=m).fit(f, outcome="Y", treatment="A", covariates=["V", "W"]).single().estimates.values())
    return e[3].psi
from sklearn.dummy import DummyRegressor
for add in (0., 1., 2.):
    print("shift", add, "a:V | outcome with no effect, constant regression %.2e | with effects, constant regression %.4f" % (fit(0, add, DummyRegressor()), fit(1, add, DummyRegressor())))
U = np.array([[1., 1.]]); T = np.array([[1., 1 + 1e-7]])
q = np.linalg.svd(U, full_matrices=False)[2]
print("span residual", np.linalg.norm(T - T @ q.T @ q), "plan tolerance 1e-6")
