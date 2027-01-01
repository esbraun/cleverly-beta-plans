"""Read the public fields on ordinary fits with no level hit."""

import hashlib
import warnings
from precision import routes, draw
import numpy as np

for k in routes:
    digest = hashlib.sha256()
    for j in range(2):
        with warnings.catch_warnings(record=True) as ws:
            warnings.simplefilter("always")
            r, n = draw(k, 0, j)
            assert all(not r[x]._level_hits for x in n)
            for e in (
                r[n[0]],
                r[n[1]],
                r.contrast(lambda p: p[0] - p[1], n),
                r.ratio(*n, kind="rr"),
                r.ratio(*n, kind="or"),
            ):
                digest.update(
                    np.array(
                        [e.psi, e.variance, e.std_error, *e.ci, e.pvalue, e._added],
                        dtype="<f8",
                    ).tobytes()
                )
                digest.update(e.influence_curve.tobytes())
                digest.update(
                    repr(
                        (
                            e.support.label,
                            e.support.reason,
                            e.inference,
                            e.variance_source,
                        )
                    ).encode()
                )
            digest.update(
                repr([(w.category.__name__, str(w.message)) for w in ws]).encode()
            )
    print(k, digest.hexdigest())


def adaptive():
    import pandas as pd
    from sklearn.dummy import DummyClassifier
    from cleverly.estimators import AdaptiveIPTW
    from cleverly.interventions import Rule, Static

    rng = np.random.default_rng(719058639)
    n = 1200
    frame = pd.DataFrame(
        dict(
            A=rng.binomial(1, 0.33, n),
            Y=rng.binomial(1, 0.4, n),
            S=rng.binomial(1, 0.4, n),
            Z=np.arange(n) % 2,
            w=rng.uniform(0.1, 3, n),
        )
    )
    for rep in (1, 3):
        digest = hashlib.sha256()
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always")
            fit = (
                AdaptiveIPTW(
                    interventions=[
                        Static(0, name="never"),
                        Rule(
                            lambda w: np.asarray(w["S"]), name="mix", rule_kind="known"
                        ),
                    ],
                    cross_fit=True,
                    repeats=rep,
                    n_folds=3,
                    random_state=719058640,
                    simultaneous=False,
                    reduced_outcome_learner=DummyClassifier(),
                )
                .fit(
                    frame,
                    outcome="Y",
                    treatment="A",
                    covariates=["S", "Z"],
                    treatment_probabilities=np.tile([0.67, 0.33], (n, 1)),
                    strata=["Z"],
                    weights="w",
                    mechanism_law="target",
                )
                .single()
            )
            estimates = list(fit.estimates.values())
            for suffix in ("", "[Z=0]", "[Z=1]"):
                names = [f"ey_regime[{arm}]{suffix}" for arm in ("mix", "never")]
                estimates.append(fit.contrast(lambda x: x[0] - x[1], names))
            for e in estimates:
                assert not e._level_hits and e.supplies_inference
                digest.update(
                    np.array(
                        [e.psi, e.variance, e.std_error, *e.ci, e.pvalue, e._added],
                        dtype="<f8",
                    ).tobytes()
                )
                digest.update(e.influence_curve.tobytes())
                digest.update(
                    repr(
                        (
                            e.support.label,
                            e.support.reason,
                            e.inference,
                            e.variance_source,
                        )
                    ).encode()
                )
            digest.update(
                repr([(w.category.__name__, str(w.message)) for w in caught]).encode()
            )
        print("adaptive", rep, len(estimates), digest.hexdigest())


adaptive()
