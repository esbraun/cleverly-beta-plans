"""X173 p06: user equivalence bands, band validation, ratio estimands, tiny n, reproducibility.

Promises probed (pinned tmle 828bb2c7):
- UG refutation.md 215-216: fewer than 400 draws print the numbers with no pass or fail.
- EquivalenceBands docstring: minimum_draws is "the fewest draws at which the bands are
  calibrated"; below it a reading prints at L1.
- TR validation-methods.md: generated-outcome verdicts read at L2 from the registered
  calibration (400 draws, default bands).
- refute(random_state=...) reproduces the same draws.

Usage: python -I p06_bands_edges.py   (writes results/p06_bands_edges.json)
"""

import json
import sys
import warnings
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
warnings.simplefilter("ignore")
import numpy as np  # noqa: E402

import cleverly as cl  # noqa: E402
import cleverly.validation as cv  # noqa: E402
from cleverly.validation import EquivalenceBands  # noqa: E402
from _law import fit, frame  # noqa: E402

OUT = HERE.parent / "results" / "p06_bands_edges.json"
ROWS = []


def record(case, **kw):
    ROWS.append({"case": case, **kw})
    print(ROWS[-1], flush=True)
    OUT.write_text(json.dumps(ROWS, indent=1, default=str))


def summarize(t):
    return {
        "rung": t.rung,
        "passed": t.passed,
        "readings": [
            (x.name, round(float(x.estimate), 4), x.inside, x.carries_verdict) for x in t.readings
        ],
    }


def run(case, r, test, n, bands=None, **kw):
    try:
        extra = {} if bands is None else {"outcome_bands": bands}
        rep = cv.refute(r, tests=(test,), n_replicates=n, random_state=3, **extra, **kw)
        record(case, test=test, n=n, bands=str(bands), **summarize(rep[test]))
        return rep[test]
    except Exception as e:  # noqa: BLE001
        record(case, test=test, n=n, bands=str(bands), error=type(e).__name__, message=str(e)[:300])
        return None


def main():
    if sys.argv[1:] == ["ratio"]:
        # Rerun only section 4, keeping the other recorded rows.
        ROWS.extend(r for r in json.loads(OUT.read_text()) if not r["case"].startswith("ratio-"))
        ratio()
        return
    g = fit(frame(1000, 173_960_001), seed=1)  # correctly specified Gaussian fit

    # 1. The minimum_draws gate: defaults at 10 draws (control) vs a user minimum_draws=10.
    for test in ("simulated_outcome", "dummy_outcome", "plasmode"):
        run(f"defaults-10-{test}", g, test, 10)
        run(f"min10-10-{test}", g, test, 10, EquivalenceBands(minimum_draws=10))
    # 1b. A permissive user band turns the 10-draw reading into a pass at L2.
    wide = EquivalenceBands(bias=50.0, se_ratio=(0.01, 100.0), coverage=(0.0, 1.0), minimum_draws=10)
    run("wide-min10-sim", g, "simulated_outcome", 10, wide)
    # 1c. minimum_draws=2 with 10 draws (allowed by __post_init__).
    run("min2-10-sim", g, "simulated_outcome", 10, EquivalenceBands(minimum_draws=2))
    # 1d. Reassignment control: same user bands must not give a verdict.
    run("min10-10-reassignment", g, "reassignment", 10, EquivalenceBands(minimum_draws=10))

    # 2. Band validation.
    for label, kw in [
        ("coverage-outside-01", dict(coverage=(-3.0, 7.0))),
        ("se_ratio-negative", dict(se_ratio=(-1.0, 0.5))),
        ("bias-nan", dict(bias=float("nan"))),
        ("bias-inf", dict(bias=float("inf"))),
        ("min-draws-float", dict(minimum_draws=10.5)),
        ("coverage-string", dict(coverage="ab")),
    ]:
        try:
            b = EquivalenceBands(**kw)
            record(f"bands-{label}", accepted=True, bands=str(b))
        except Exception as e:  # noqa: BLE001
            record(f"bands-{label}", accepted=False, error=type(e).__name__, message=str(e)[:200])

    # 3. Reproducibility under random_state.
    vals = []
    for rs in (3, 3, 4):
        rep = cv.refute(g, tests=("simulated_outcome",), n_replicates=10, random_state=rs)
        vals.append(np.asarray(rep["simulated_outcome"].values, dtype=float))
    record(
        "reproducible-random_state",
        same_seed_equal=bool(np.array_equal(vals[0], vals[1])),
        other_seed_differs=not bool(np.array_equal(vals[0], vals[2])),
    )

    ratio()
    tiny()


def ratio():
    # 4. Ratio estimands on a binary fit (scale of the declared effect and of the reading).
    fb = frame(1000, 173_960_002, kind="binary")
    s = cl.CausalStudy(fb, design=cl.PointTreatment(outcome="Y", treatment="A", adjustment=["W1", "W2"]))
    from sklearn.linear_model import LinearRegression, LogisticRegression

    for est in (cl.RiskRatio(), cl.OddsRatio()):
        name = type(est).__name__
        try:
            rb = s.estimate(est, outcome_learner=LogisticRegression(), treatment_learner=LogisticRegression(),
                            cross_fit=False, random_state=1)
        except Exception as e:  # noqa: BLE001
            record(f"ratio-{name}-fit", error=type(e).__name__, message=str(e)[:300])
            continue
        for test in ("simulated_outcome", "dummy_outcome", "plasmode", "reassignment"):
            proc = {}
            if test == "simulated_outcome":
                proc = {"simulated_outcome": cv.BernoulliAdjustmentOutcome()}
            elif test == "dummy_outcome":
                proc = {"dummy_outcome": cv.BernoulliAdjustmentOutcome(effect=0.0, adjustment_scale=0.0)}
            elif test == "plasmode":
                proc = {"simulated_outcome": cv.BernoulliAdjustmentOutcome()}
            try:
                rep = cv.refute(rb, tests=(test,), n_replicates=10, random_state=3,
                                estimand=next(iter(rb.estimates)), **proc)
                t = rep[test]
                record(f"ratio-{name}-{test}", declared_effect=t.declared_effect,
                       mean_value=float(np.nanmean(np.asarray(t.values, dtype=float))), **summarize(t))
            except Exception as e:  # noqa: BLE001
                record(f"ratio-{name}-{test}", error=type(e).__name__, message=str(e)[:300])



def tiny():
    from sklearn.linear_model import LinearRegression

    # 5. Tiny n.
    for n in (40, 80):
        try:
            rt = fit(frame(n, 173_960_100 + n), seed=1, outcome=LinearRegression())
        except Exception as e:  # noqa: BLE001
            record(f"tiny-n{n}-fit", error=type(e).__name__, message=str(e)[:200])
            continue
        for test in ("simulated_outcome", "dummy_outcome", "plasmode", "reassignment"):
            run(f"tiny-n{n}-{test}", rt, test, 10)


if __name__ == "__main__":
    main()
