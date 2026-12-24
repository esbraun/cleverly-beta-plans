"""Small deterministic reproduction at cleverly-tmle 8eb4dc1501c8."""
from pathlib import Path
import os
import warnings

import cleverly
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression

from cleverly.estimators import TMLE
from cleverly.inference import Transform
from cleverly.inference.bootstrap import BootstrapResult
from cleverly.inference.results import (
    covariance_rule,
    derived_bootstrap,
    estimate_covariance,
    linear_functional,
    median_covariance,
    median_derived,
    ratio_contrast,
    shared_partition,
    smooth_contrast,
    transform_estimate,
    with_derived_bootstrap,
)

assert Path(cleverly.__file__).resolve().is_relative_to(Path(os.environ["PYTHONPATH"]).resolve())
print("cleverly imported from requested PYTHONPATH")

# Every cluster has four rows in each treatment arm. Outcome counts differ
# across clusters and arms. There is no simulated or resampled data.
cluster = np.repeat(np.arange(48), 8)
row = np.tile(np.arange(8), 48)
arm = row % 2
within_arm = row // 2
outcome = (within_arm < 1 + cluster % 3 + arm * (cluster % 4 != 0)).astype(int)
frame = pd.DataFrame({"Y": outcome, "A": arm, "W": (cluster % 5) - 2, "cl": cluster})
n = len(frame)
names = ["ey1", "ey0"]


def fit(options, repeats=1):
    return TMLE(
        outcome_learner=LogisticRegression(),
        treatment_learner=LogisticRegression(),
        simultaneous=False,
        family="binomial",
        random_state=42,
        estimands=tuple(names),
        repeats=repeats,
        **options,
    ).fit(frame, outcome="Y", treatment="A", covariates=["W"], id="cl").single()


def difference(x):
    return float(x[0] - x[1])


def contrast(estimates, **kw):
    return smooth_contrast(
        estimates, difference, names, n=n, gradient=lambda _: np.array([1.0, -1.0]), **kw
    )


def describe(value):
    if hasattr(value, "n_clusters"):
        return (
            f"var={value.variance:.12g} se={value.std_error:.12g} "
            f"clusters={value.n_clusters} inference={value.inference}"
        )
    if isinstance(value, np.ndarray):
        return np.array2string(value, precision=12)
    if hasattr(value, "acceleration"):
        return f"a={value.acceleration:.12g} ci={value.ci}"
    if hasattr(value, "folds"):
        return f"{len(value.folds)} folds; cluster codes stored={value.cluster is not None}"
    return repr(value)


def compare(label, fn, codes):
    outcomes = []
    for variant, kw in (("omitted", {}), ("explicit", {"cluster": codes})):
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always")
            try:
                result = fn(**kw)
                description = describe(result)
                outcomes.append(result)
                print(f"{label:25} {variant:8} {description}", end="")
            except Exception as error:
                outcomes.append(None)
                print(f"{label:25} {variant:8} {type(error).__name__}: {error}", end="")
            print(f" [warnings={len(caught)}]")
    omitted, explicit = outcomes
    if omitted is not None and explicit is not None:
        if hasattr(omitted, "n_clusters"):
            print(f"  variance ratio {omitted.variance / explicit.variance:.12g}")
        if isinstance(omitted, np.ndarray):
            print(f"  equal matrix: {np.array_equal(omitted, explicit)}")


def bootstrap_fixture(estimates, codes):
    # Fixed example summaries exercise the conditional BCa acceleration route.
    # These are fabricated stored draw vectors, not executed bootstrap fits.
    draws = {
        name: estimate.psi + np.linspace(-0.05, 0.05, 41) * (index + 1)
        for index, (name, estimate) in enumerate(estimates.items())
    }
    boot = BootstrapResult(draws=draws, n_requested=41, n_failed=0, resampling="cluster")
    augmented = {
        name: estimate.with_bootstrap(
            boot.interval(name, 0.05, interval="bca", estimate=estimate.psi, acceleration=0.0)
        )
        for name, estimate in estimates.items()
    }
    derived = contrast(estimates, cluster=codes)
    compare(
        "derived_bootstrap (BCa)",
        lambda **kw: derived_bootstrap(
            augmented, boot, names, difference, alpha=0.05, derived=derived, **kw
        ),
        codes,
    )
    compare(
        "with_derived_bootstrap",
        lambda **kw: with_derived_bootstrap(
            derived, augmented, boot, names, difference, **kw
        ).bootstrap,
        codes,
    )


def probe(label, options):
    result = fit(options)
    estimates = result.estimates
    codes = result.data.cluster
    print(f"\n{label}, n={result.n}, n_repeats={result.n_repeats}")
    for name in names:
        estimate = estimates[name]
        print(f"{name}: {describe(estimate)} rule={estimate.covariance_rule} "
              f"cluster_terms={estimate.cluster_terms is not None}")
        assert estimate.n_clusters == 48 and estimate.n == n
    kw = {"n": n}
    compare(
        "transform_estimate",
        lambda **cl: transform_estimate(estimates["ey1"], Transform.log(), **cl),
        codes,
    )
    compare("smooth_contrast", lambda **cl: contrast(estimates, **cl), codes)
    compare(
        "ratio_contrast",
        lambda **cl: ratio_contrast(estimates, *names, name="rr", **kw, **cl),
        codes,
    )
    compare(
        "linear_functional",
        lambda **cl: linear_functional(
            estimates, {"ey1": 1.0, "ey0": -1.0}, name="linear", scale="difference", **kw, **cl
        ),
        codes,
    )
    compare("estimate_covariance", lambda **cl: estimate_covariance(estimates, names, **cl), codes)
    compare(
        "covariance (singleton)",
        lambda **cl: estimate_covariance(estimates, names[:1], **cl),
        codes,
    )
    compare("covariance_rule", lambda **cl: covariance_rule(estimates, names, **cl), codes)
    compare(
        "shared_partition",
        lambda **cl: shared_partition(estimates, names, estimates["ey1"].covariance_rule, **cl),
        codes,
    )
    bootstrap_fixture(estimates, codes)

    # In-sample has no repeated split. A singleton sequence exercises the
    # helpers' arithmetic in that case; cross-fitted fits use three genuine splits.
    repeated = fit(options, repeats=3) if options["cross_fit"] else result
    per_draw = repeated._draws_of(names, "probe") if options["cross_fit"] else [estimates]
    print(f"median helper draws={len(per_draw)}")
    compare("median_covariance", lambda **cl: median_covariance(per_draw, names, **cl), codes)
    compare(
        "median_covariance (1D)",
        lambda **cl: median_covariance(per_draw, names[:1], **cl),
        codes,
    )

    # The callback knows the codes, as result.contrast does. Omitting only
    # median_derived's own cluster argument isolates the outer entry point.
    def callback(draw):
        return smooth_contrast(
            draw, lambda x: float(x[0] + x[1]), names, n=n,
            gradient=lambda _: np.ones(2), cluster=codes, scale="level",
        )

    compare("median_derived (plain)", lambda **cl: median_derived(per_draw, callback, **cl), codes)
    compare(
        "median_derived (log)",
        lambda **cl: median_derived(per_draw, callback, transform=Transform.log(), **cl),
        codes,
    )


if __name__ == "__main__":
    for label, options in (
        ("in-sample", {"cross_fit": False}),
        ("stacked", {"cross_fit": True, "n_folds": 4}),
        ("fold-evaluated", {"cross_fit": True, "n_folds": 4, "cv_evaluation": True}),
    ):
        probe(label, options)
