"""Two fixed-input public reporting checks. No raw rows or figure files."""
import json
import sys
import warnings

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression, LogisticRegression

from cleverly.datasets import make_longitudinal
from cleverly.estimators import AdaptiveIPTW
from cleverly.learners import GLM
from cleverly.longitudinal import ParametricGFormula, SequentialGComputation, SequentialIPW
from cleverly.plotting import forest


def emit(case, **fields):
    print(json.dumps(dict(case=case, **fields), allow_nan=False), flush=True)


def report(fit):
    return dict(method=fit.fitted_method, summary=str(fit.summary()), estimates={
        key: dict(psi=float(e.psi), inference=e.inference, support=e.support.label)
        for key, e in fit.estimates.items()
    })


def compare_labels():
    frame, _ = make_longitudinal(n=300, seed=0)
    roles = dict(outcome="Y", treatment=["A1", "A2"], baseline=["W1", "W2"],
                 time_varying=[[], ["L2"]], censoring=["C1", "C2"])
    base = dict(regimens={"always": 1, "never": 0}, reference="never", random_state=0)
    fits = [
        SequentialGComputation(**base, outcome_learner=GLM()).fit(frame, **roles),
        SequentialIPW(**base, treatment_learner=GLM()).fit(frame, **roles),
        ParametricGFormula(**base, covariate_types={"L2": "normal"}, n_draws=20).fit(frame, **roles),
    ]
    emit("fits", results=[report(fit) for fit in fits])
    for case, labels in [("automatic", None), ("explicit", ["G", "I", "P"])]:
        fig = forest(*fits, labels=labels)
        try:
            ticks = [[tick.get_text() for tick in ax.get_yticklabels()] for ax in fig.axes]
            emit(case, expected_prefixes=labels or ["g-computation", "IPW", "parametric g-formula"],
                 ticks=ticks)
        finally:
            plt.close(fig)


def compare_forms():
    rng = np.random.default_rng(0)
    w = rng.normal(size=600)
    g = 1 / (1 + np.exp(-.8 * w))
    a = rng.binomial(1, g)
    y = rng.binomial(1, 1 / (1 + np.exp(-(.5*a + .7*w))))
    frame = pd.DataFrame(dict(W=w, A=a, Y=y))
    for form in ("targeted", "one_step"):
        fit = AdaptiveIPTW(
            form=form, treatment_learner=LogisticRegression(),
            reduced_outcome_learner=LinearRegression(), estimands=["ey1", "ey0", "ate"],
            cross_fit=False, simultaneous=False, random_state=0,
        ).fit(frame, outcome="Y", treatment="A", covariates=["W"]).single()
        record = fit.extra["adaptive_iptw"]
        emit(form, **report(fit), rounds=int(record.rounds), stop=record.stop,
             expected_mechanism="initial" if form == "one_step" else "last round",
             one_step={k: float(v[0]) for k, v in record.one_step.items()},
             targeted={k: float(v[0]) for k, v in record.targeted.items()},
             result_full=str(fit.summary(detail="full")),
             record_full=str(record.summary(detail="full")))


if __name__ == "__main__":
    emit("revision", plans=sys.argv[1], library="e42b72ba6b8aea7dde178f4c02ab8eb85654a62e")
    errors = []
    for name, check in [("forest", compare_labels), ("adaptive_iptw", compare_forms)]:
        with warnings.catch_warnings(record=True) as seen:
            warnings.simplefilter("always")
            try:
                check()
            except Exception as exc:
                errors.append(name)
                emit("error", check=name, kind=type(exc).__name__, message=str(exc))
            finally:
                emit("warnings", check=name, observed=[
                    [warning.category.__name__, str(warning.message)] for warning in seen
                ])
    sys.exit(int(bool(errors)))
