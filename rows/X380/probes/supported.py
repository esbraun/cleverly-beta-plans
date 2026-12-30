"""T49.clustered public projections on three laws, 800 equal clusters each."""
import sys
import warnings
import numpy as np
from scipy.special import expit
from sklearn.linear_model import LogisticRegression
from cleverly import CausalStudy
from tests.studies import conditional_projection as C
import rank

GROUP = C.GROUP_BY_LABEL["clustered_4k"]
CASES = ("reference","rare","thin")
rank.CASES += [(name,800,5) for name in CASES]


def fit(case, x, verbose=False):
    name = case[0]
    rng = np.random.default_rng([380, 49, CASES.index(name), x])
    frame = C.sample("clustered",4000,rng)
    if name != "reference":
        v = frame.W1.to_numpy()
        if name == "thin":
            v = (v > .78).astype(float)
            frame["W1"] = v
        u = np.repeat(rng.normal(size=800),5)
        p = expit(-3 + 2.5*v - .7*frame.A + frame.W2 + u)
        frame["Y"] = rng.binomial(1,p).astype(float)
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        effect = CausalStudy(frame,design=C.design(GROUP)).identify(C.estimand(GROUP))
        try:
            r = effect.estimate(outcome_by_arm=True, n_folds=3,
                outcome_learner=LogisticRegression(max_iter=2000),
                treatment_learner=LogisticRegression(max_iter=2000),
                random_state=x, simultaneous=False)
        except Exception as err:
            if verbose:
                print(repr(err))
            return type(err).__name__
        out = []
        for key,e in r.estimates.items():
            ci = e.ci if e.supplies_inference else (np.nan, np.nan)
            if verbose:
                print(x, key, e.psi, e.plugin_std_error, ci, e.inference,
                      e.support.label, e.support.row, e.support.reason[:180])
            out.append((float(e.plugin_std_error), int(e.support.label=="supported"),
                        float(e.psi), *map(float,ci), str(e.inference)))
        assert len(out)==3
        return out, tuple(sorted(set(z.category.__name__ for z in caught)))


rank.draw=fit
if __name__ == "__main__":
    if sys.argv[1]=="table":
        for i in range(3,6):
            rank.table(i)
    elif sys.argv[1]=="check":
        for i in range(3,6):
            fit(rank.CASES[i],49999,True)
    else:
        rank.run(int(sys.argv[1]))
