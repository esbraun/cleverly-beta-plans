"""Run from the worktree with its own src and root on PYTHONPATH."""

from pathlib import Path
import sys
import warnings
from hashlib import sha256

import cleverly
import numpy as np
import pandas as pd
from cleverly.estimators.serialize import dumps, loads
from tests.unit.test_static_rr_interval import _fit

assert Path(cleverly.__file__).resolve().parents[2] == Path.cwd()
print(Path.cwd().name, "src/cleverly/__init__.py verified")
warnings.simplefilter("ignore")


def sample():
    rng = np.random.default_rng([5876, 900])
    n = 2000
    w = rng.binomial(1, 0.5, n)
    a = rng.binomial(1, 0.15, n)
    y = rng.binomial(1, np.where(w, 1 - 0.02 * (1 + 5 * a), 0.02 / 50))
    return pd.DataFrame({"Y": y, "W": w, "A": a})


def show(f):
    print([(k, e.interval_scale, e._static_rr) for k, e in f.estimates.items()])
    try:
        print([n.text for n in f.summary().notes if n.code == "skew_widened"])
    except ValueError as exc:
        assert "two notes share a code" in str(exc)
        print("ValueError", exc)


for repeats in (3, 1):
    for targets in (
        ("rr", "ate"),
        ("rr", "par"),
        ("rr", "paf"),
        ("rr", "ate", "par", "paf"),
    ):
        print("repeats", repeats, targets)
        fit = _fit(sample(), targets=targets, repeats=repeats)
        show(fit)
        if targets == ("rr", "ate") and repeats == 3:
            print("reloaded")
            show(loads(dumps(fit)))

if Path.cwd().name == "main":
    from tests.unit.test_hidden_variance_refits import _point_fit
    from cleverly.interventions import Static
    from cleverly.exceptions import CapabilityError

    for repeats in (1, 3):
        arms = _fit(
            sample(), targets=("rr", "ate", "att", "atc", "ey", "or"), repeats=repeats
        )
        print(
            "arm targets",
            repeats,
            "ATE has components",
            arms["ate"].components is not None,
        )
        show(arms)
    _, policy = _point_fit()
    show(policy)
    ratio = policy.ratio("ey_regime[rare]", "ey_regime[always 0]")
    print(
        "derived policy ratio",
        ratio.interval_scale,
        ratio._static_rr,
        list(policy.estimates),
    )
    assert ratio.reads_skew_t and not ratio._static_rr
    try:
        _fit(sample(), targets=("rr",), interventions=[Static(0), Static(1)])
    except (ValueError, CapabilityError) as exc:
        print(str(exc).split(".")[0])
    else:
        raise AssertionError("arm rr accepted on regime axis")

    from tests.unit.test_policy_ratio_interval import _ix, _lr
    from sklearn.linear_model import LinearRegression
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import PolynomialFeatures

    # Same data and learners as test_mediation_rare.

    from cleverly.data.mediation_data import MediationData
    from cleverly.estimators.mediation import MediationTMLE

    rng = np.random.default_rng(952)
    n = 2000
    w = rng.binomial(1, 0.5, n)
    a = rng.binomial(1, 0.3, n)
    z = rng.binomial(1, 0.4 + 0.2 * a)
    m = rng.binomial(1, 0.3 + 0.2 * a)
    y = rng.binomial(1, 0.005 + 0.015 * m)
    data = MediationData.from_design(
        pd.DataFrame({"W": w, "A": a, "Z": z, "M": m, "Y": y}).astype(float),
        outcome="Y",
        treatment="A",
        covariates=["W"],
        mediators=["M"],
        confounder="Z",
        family="binomial",
    )
    fit = MediationTMLE(
        scale="ratio",
        outcome_learner=_ix(),
        treatment_learner=_lr(),
        intermediate_learner=_ix(),
        mediated_treatment_learner=_ix(),
        mediated_intermediate_learner=_ix(),
        pseudo_learner=make_pipeline(
            PolynomialFeatures(2, interaction_only=True), LinearRegression()
        ),
        n_folds=5,
        random_state=1,
    ).fit(data)
    show(fit)
    assert not any(e._static_rr for e in fit.estimates.values())

else:
    for name in ("rr", "ate", "par", "paf"):
        summary = _fit(sample(), targets=(name,), repeats=3).summary()
        for render in (summary.as_text, summary.as_html):
            print(name, render.__name__, sha256(render().encode()).hexdigest())

if "--plots" in sys.argv:
    from cleverly import plotting
    import matplotlib.pyplot as plt

    mixed = _fit(sample(), targets=("rr", "ate"), repeats=3)
    for label, result in (("fit", mixed), ("reload", loads(dumps(mixed)))):
        frame = result.to_frame()
        assert len(frame) == 2
        print(label, "to_frame", frame.shape)
        for plot in (
            "forest",
            "influence",
            "overlap",
            "balance",
            "calibration",
            "repeats",
        ):
            fig = result.plot() if plot == "forest" else getattr(plotting, plot)(result)
            fig.canvas.draw()
            assert fig.axes
            print(
                label,
                plot,
                len(fig.axes),
                "axes",
                len(plotting.notes(fig)),
                "plot notes",
            )
            plt.close(fig)
    print("Frame and six plots passed before and after reload")
