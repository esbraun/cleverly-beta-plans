"""X415 follow-up witnesses on BASE. Use the library root and src on PYTHONPATH."""

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression

from cleverly.estimators import DRTMLE
from cleverly.riesz import DirectRiesz
from tests.unit import _capability_sweep_support as s
from tests.unit import test_riesz_direct as r


def learner():
    return LogisticRegression(C=np.inf, tol=1e-11, max_iter=5000)


def padded(x):
    x = x.assign(wt=1.05 + 0.3 * (np.arange(len(x)) % 3))
    extra = x.sample(60, random_state=1).assign(wt=0.0)
    return x, pd.concat([x, extra], ignore_index=True)


def shift():
    x = s._linear_frame()

    def value(y):
        fit = s._iptw(tol=1e-12, max_iter=1000)
        return fit.fit(x.assign(Y=y), outcome="Y", treatment="A").single()["ate"].psi

    a = value(x.Y)
    for offset in (0, 7):
        b = value(offset + 4 * x.Y) / 4
        print("iptw", offset, a, b, b - a)


def drift():
    for x in padded(s.make_binary_outcome(n=240, seed=11)[0]):
        opts = s.linear_drtmle(
            cross_fit=False, estimands=("ate",), treatment_learner=learner(),
            reduced_treatment_learner=learner(),
        )
        e = DRTMLE(**opts).fit(x, outcome="Y", treatment="A", weights="wt").single()["ate"]
        print("drtmle", len(x), e.psi, e.std_error, e.ci)


def direct():
    x, z = padded(r._arm_law(400, 3)[0])

    def fit(frame, penalty, dictionary=None):
        return r._fit(
            frame, learner=learner(), design={"weights": "wt"},
            representer=DirectRiesz(penalty=penalty, dictionary=dictionary),
        )

    def folds(result):
        return np.asarray(result.split_plan.to_folds()[0].assignment)

    f, g = folds(fit(x, 0.75)), folds(fit(z, 0.75))
    p, q = np.arange(400), np.empty(460, dtype=int)
    for ix in x.assign(f=f).groupby(["A", "Y", "f"]).indices.values():
        p[ix] = ix[::-1]
    for j in range(5):
        q[g == j] = np.r_[np.flatnonzero(f == j), 400 + 12 * j + np.arange(12)]
    assert np.array_equal(np.sort(q), np.arange(460))
    for penalty, dictionary in (("cv", None), (0.75, None), (0.75, r.Additive(*r.COSINES.values()))):
        a = fit(x, penalty, dictionary)
        e = a["ate"]
        for change, data, level in (
            ("shuffle", x.iloc[p], penalty),
            ("pad", z.iloc[q], penalty),
            ("matched level", z.iloc[q], 0.75 * np.sqrt(368 / 320)),
        ):
            if change == "matched level" and penalty == "cv":
                continue
            b = fit(data.reset_index(drop=True), level, dictionary)
            order = p if change == "shuffle" else q
            assert np.array_equal(folds(b)[np.argsort(order)][:400], folds(a))
            delta = b["ate"].psi - e.psi
            print("direct", penalty, dictionary is None, change, delta,
                  delta / e.std_error if e.supplies_inference else "withheld")


if __name__ == "__main__":
    shift()
    drift()
    direct()
