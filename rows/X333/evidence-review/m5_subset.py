"""M5: a two-arm msm= without interaction whose modifier is on an income scale: does the shipped fold slice refuse it?"""
from checklib import *
from singular_fold import _orig
from cleverly.msm import MSM
TMLE._fold_estimates = _orig
def d(a, x): o = np.ones(len(x["V"])); return np.column_stack([o, o * float(a), x["V"]])
for sd in (1., 1e4, 6e4, 7e4, 8e4, 1e5):
    r = np.random.default_rng(0); n = 300; v = r.normal(size=n) * sd; a = r.binomial(1, .5, n); w = r.normal(size=n)
    f = pd.DataFrame(dict(Y=5 + a * (1 + v / sd) + w + r.normal(size=n), A=a, V=v, W=w))
    for s in ("pooled", "fold"):
        try:
            res = TMLE(outcome_learner=LinearRegression(), treatment_learner=DummyClassifier(), n_folds=5, random_state=0, simultaneous=False, targeting_scheme=s, q_bounds=(-20., 30.),
              msm=MSM(design=d, terms=("i", "a", "V"), link="identity", design_kind="known")).fit(f, outcome="Y", treatment="A", covariates=["V", "W"]).single(); print(sd, s, "%.8f" % (last(res).psi * sd))
        except Exception as x: print(sd, s, type(x).__name__, str(x)[-0:120])
