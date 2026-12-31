import sys
import warnings

import numpy as np
from reproduce import TMLE, Rule, Static, ai, c, contrast


def sample(i, k):
    if k.startswith("ai"):
        return ai(
            i,
            int(k[-1]),
            "targeted" if k[2] == "t" else "one_step",
            risk=0.3,
            interventions=[
                Static(0, name="never"),
                Rule(
                    lambda w: (np.asarray(w["X"]) > 0).astype(int),
                    name="d",
                    rule_kind="known",
                ),
            ],
        )
    if k == "point":
        d, t, rev, cov, q, g, kw, known = c._point(
            "two_ways", np.random.default_rng([396001, i]), 4000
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
        return f, -t if rev in contrast(f)[1].name else t
    d, t, p, q, l, g = c._longitudinal(
        "policy_pair", np.random.default_rng([396002, i]), 3000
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


def inspect(f):
    k, e = contrast(f)
    for a in [e, f.repeats[0].estimates[k]] if f.repeats else [e]:
        print(
            k,
            a.psi,
            a.bounds,
            a.interval_scale,
            a.acceleration,
            a.small_sample_df,
            a._takes_skew(),
            a.support,
            a.plugin_interval,
            [(h.name, h.psi, h.bounds, h._record is None) for h in a.components or ()],
            flush=True,
        )


if __name__ == "__main__":
    for i in range(int(sys.argv[1])):
        for k in ("ait1", "aio1", "ait5", "aio5", "point", "long"):
            with warnings.catch_warnings(record=True) as ws:
                warnings.simplefilter("always")
                f, t = sample(10000 + i, k)
                key, e = contrast(f)
                if not i:
                    inspect(f)
                    print(set(str(w.message)[:140] for w in ws))
                print(
                    "fit",
                    i,
                    k,
                    e.psi,
                    *e.plugin_interval,
                    e.support.label,
                    e.interval_scale,
                    e.supplies_inference,
                    sum(a.estimates[key]._added > 0 for a in f.repeats or [f]),
                    ",".join(sorted(set(w.category.__name__ for w in ws))) or "-",
                    flush=True,
                )
