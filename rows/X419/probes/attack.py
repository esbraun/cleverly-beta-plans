from check import fit, DummyClassifier, np
from mass import zero
from cleverly.estimators.serialize import loads, dumps
import warnings

w = np.array([1., 2., 0., 1.])
r = np.arange(4)
for g in (np.array([0., 0., .7, 0.]), np.array([0., 0., .7, .2]),
          np.array([1e-300, 0., 0., 0.])):
    print(g, [zero(g, w, k) for k in (r, r[:2], r[2:], r[2:3])])
    assert zero(g, w, r) == zero(g, w*100, r[::-1])
    assert zero(g, w, r) == zero(np.repeat(g, 2), np.repeat(w, 2), np.arange(8))
print("underflow", 1e-300 * 1e-40, zero(np.array([1e-300]), np.array([1e-40]), r[:1]))
for bound in (.001, .025, .15):
    f, m, _ = fit(0, "att", DummyClassifier(strategy="most_frequent"),
                  cross_fit=True, n_folds=5, repeats=3, g_bounds=bound)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        a = loads(dumps(f))
        print(bound, m, f["att"].psi, a["att"].ci,
              a.contrast(lambda v: 2*v[0], ["att"]).psi)

from check import TMLE, pd

x = np.arange(500)
for constant in (False, True):
    frame = pd.DataFrame(dict(X=x, A=x % 5 == 0, Y=(x % 3 == 0)*float(not constant),
                              W=(x % 11 != 0)*1., C=x//5, S=x % 2))
    with warnings.catch_warnings(record=True):
        try:
            b = TMLE(estimands=("att", "ate"), cross_fit=False, outcome_by_arm=True,
                     treatment_learner=DummyClassifier(strategy="most_frequent"),
                     outcome_learner=DummyClassifier(), random_state=419170936).fit(
                frame, treatment="A", outcome="Y", covariates=["X", "S"],
                weights="W", id="C", strata=["S"]).single()
            print(constant, b["att"].psi, b["att"].inference, b["ate"].psi)
        except (ValueError, RuntimeError) as e:
            print(type(e).__name__, str(e)[:180])
