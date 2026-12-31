"""Run with start and count. Laws from X396 and archived X334."""

import sys
import warnings

import numpy as np
import pandas as pd
from cleverly.estimators import TMLE, AdaptiveIPTW
from cleverly.interventions import Rule, Static
from tests.studies import adaptive_iptw_laws as laws
from tests.studies import correlated_contrast_interval as c


def ai(i, rep, form="targeted", risk=0.1, n=4000, **opts):
    r = np.random.default_rng([3533, n, i])
    S = r.binomial(1, 0.05, n)
    A = r.binomial(1, 0.1, n)
    Y = r.binomial(1, np.where(S, risk, 0.2))
    d = pd.DataFrame(dict(Y=Y, A=A, S=S, X=r.normal(size=n)))
    g = np.tile([0.9, 0.1], (n, 1))
    kw = dict(
        reduced_outcome_learner=laws.DesignBasisGLM(1),
        simultaneous=False,
        form=form,
        random_state=i,
        cross_fit=True,
        n_folds=5,
        interventions=[
            Static(0, name="never"),
            Rule(lambda w: np.asarray(w["S"]).astype(int), name="d", rule_kind="known"),
        ],
    )
    if rep > 1:
        kw.update(repeats=rep)
    kw.update(opts)
    return AdaptiveIPTW(**kw).fit(
        d, outcome="Y", treatment="A", covariates=["S", "X"], treatment_probabilities=g
    ).single(), 0.0


def fit(i, kind):
    if kind.startswith("ai"):
        return ai(i, int(kind[-1]))
    if kind == "point":
        d, t, rev, cov, q, g, kw, known = c._point(
            "hidden_side", np.random.default_rng([3340018, i]), 6000
        )
        f = (
            TMLE(
                outcome_learner=q,
                treatment_learner=g,
                cross_fit=True,
                n_folds=2,
                repeats=3,
                simultaneous=False,
                random_state=0,
                **kw,
            )
            .fit(d, outcome="Y", treatment="A", covariates=list(cov), **known)
            .single()
        )
        return f, -t if rev and rev in contrast(f)[1].name else t
    d, t, p, q, l, g = c._longitudinal(
        "two_stochastic", np.random.default_rng(171000 + i), 3000
    )
    return c.LTMLE(
        p,
        reference="zero",
        n_folds=2,
        repeats=3,
        simultaneous=False,
        random_state=0,
        outcome_learner=q,
        pseudo_learner=l,
        treatment_learner=g,
    ).fit(
        d,
        outcome="Y",
        treatment=("A1", "A2"),
        baseline=("W",),
        time_varying=((), ("L2",)),
    ), t


def contrast(f):
    return next((k, v) for k, v in f.estimates.items() if k.startswith("ate"))


if __name__ == "__main__":
    start, count = map(int, sys.argv[1:])
    for i in range(start, start + count):
        for kind in ("ai1", "ai5", "point", "long"):
            with warnings.catch_warnings(record=True) as w:
                warnings.simplefilter("always")
                f, t = fit(i, kind)
                k, e = contrast(f)
                a = f.repeats[0].estimates[k] if f.repeats else e
                print(
                    i,
                    kind,
                    e.support.label,
                    e.psi,
                    *e.plugin_interval,
                    t,
                    e._added,
                    a._added,
                    e.supplies_inference,
                    a.plugin_interval[0] <= t <= a.plugin_interval[1],
                    ",".join(sorted(set(x.category.__name__ for x in w))) or "-",
                    flush=True,
                )
