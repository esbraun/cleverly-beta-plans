"""Run from each worktree with that worktree on PYTHONPATH."""

from pathlib import Path
import hashlib, json, warnings
import cleverly
import numpy as np
from dataclasses import replace
from sklearn.linear_model import LinearRegression
from tests.unit import test_contrast_conveniences as t, test_policy_ratio_interval as x
from tests.unit.test_hidden_variance_refits import _point_fit
from tests.unit.test_mediation_incremental import _cached
from tests.unit import test_replicate_weights as rw
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "probes"))
from reproduce import fit, TMLE, LogisticRegression, pd

assert Path(cleverly.__file__).resolve().is_relative_to(Path("src").resolve())
records = {}


def take(key, e, point=False):
    values = [e.psi, e.variance, e.plugin_std_error, e.effective_df, e.acceleration, e._added]
    if not point:
        values.extend(
            [*e.plugin_interval, e.wald_test(1.0).pvalue if e.transform else e._plugin_pvalue()]
        )
    if e.bootstrap is not None:
        b = e.bootstrap
        values.extend([*b.ci, *b.draws])
    records[key] = [
        e.name,
        e.support.label,
        e.support.row,
        e.inference,
        None if point else e.interval_scale,
        hashlib.sha256(
            np.asarray(values, dtype="<f8").tobytes() + e.influence_curve.tobytes()
        ).hexdigest(),
    ]


def run():
    e, _, result, (W, A, Y) = fit(2, targets=("ey", "rr", "or", "ate"))
    r = result.single()
    for name, m in r.estimates.items():
        take(name, m, name == "rr")
    take(
        "callback",
        r.contrast(
            lambda p: p[0] / p[1],
            ["ey[1]", "ey[0]"],
            name="rr",
            scale="ratio",
            gradient=lambda p: np.array([1 / p[1], -p[0] / p[1] ** 2]),
        ),
    )
    take("reference", replace(e, reference_df=7.0))
    take("curve_t", replace(e, curve_t_reference=True))
    take("ordinary", fit(10, law=(1000, 0.5, 0.3, 0.5), targets=("rr",))[0])
    frame = pd.DataFrame(dict(W=W, A=A, Y=Y, row=np.arange(len(Y)), c=np.arange(len(Y)) // 4))
    for id in ("row", "c", None):
        model = TMLE(
            outcome_learner=LogisticRegression(C=1e6, max_iter=500),
            treatment_learner=LogisticRegression(C=1e6, max_iter=500),
            estimands=("ey", "rr"),
            random_state=2,
            n_folds=5,
            simultaneous=False,
            n_bootstrap=5 if id is None else 0,
        )
        f = model.fit(frame, treatment="A", outcome="Y", covariates=["W"], id=id).single()
        take(str(id), f["rr"], id is None)
        take(str(id) + " derived", f.ratio("ey[1]", "ey[0]"), id is None)
    for tag, settings in [
        ("fold", dict(targeting_scheme="fold")),
        ("stopped", dict(step_bound=1e-8, step_search=False, max_iter=1)),
        ("cv", dict(cv_evaluation=True)),
        ("all_one", {}),
        ("constant", {}),
    ]:
        data = (
            frame.assign(Y=1)
            if tag == "all_one"
            else frame.assign(Y=np.where(A == 1, 1, Y))
            if tag == "constant"
            else frame
        )
        try:
            obj = (
                TMLE(
                    outcome_learner=LogisticRegression(C=1e6, max_iter=500),
                    treatment_learner=LogisticRegression(C=1e6, max_iter=500),
                    estimands=("rr",),
                    random_state=2,
                    n_folds=5,
                    simultaneous=False,
                    **settings,
                )
                .fit(data, outcome="Y", treatment="A", covariates=["W"])
                .single()
            )
            take(tag, obj["rr"], tag == "stopped")
        except ValueError as exc:
            assert tag in ("cv", "all_one")
            records[tag] = [type(exc).__name__, str(exc)]
    summary = f.bootstrap.interval(
        "rr", e.alpha, interval="bca", estimate=e.psi, acceleration=e.acceleration
    )
    records["bca"] = list(summary.ci)
    from cleverly.inference import Transform

    take(
        "transform",
        r.contrast(
            lambda p: p[0] / p[1],
            ["ey[1]", "ey[0]"],
            transform=Transform.log(),
            gradient=lambda p: np.array([1 / p[1], -p[0] / p[1] ** 2]),
        ),
    )
    cont = (
        TMLE(
            outcome_learner=LinearRegression(),
            treatment_learner=LogisticRegression(),
            cross_fit=False,
            estimands=("ey",),
            random_state=2,
            simultaneous=False,
        )
        .fit(frame.assign(Y=Y + 0.01 * W), treatment="A", outcome="Y", covariates=["W"])
        .single()
    )
    take("continuous", cont.ratio("ey[1]", "ey[0]"))
    f, d = rw._brr_frame()
    take("replicates", rw._fit(rw._tmle(estimands=("rr",)), rw._data(f, replicates=d))["rr"])
    take("longitudinal", t.end_fit.__wrapped__().ratio("ey_regimen[always]", "ey_regimen[never]"))
    h = t.survival_law.HORIZONS[0]
    take(
        "survival",
        t.survival_fit.__wrapped__().ratio(
            f"risk_regimen[always @ t={h}]", f"risk_regimen[never @ t={h}]"
        ),
    )
    take("mediation", _cached("with_z").ratio("ey_med_ipsi[odds x0.5]", "ey_med_ipsi[odds x2]"))
    for repeats in (1, 3):
        _, obj = _point_fit(repeats)
        shared = obj.ratio("ey_regime[rare]", "ey_regime[always 0]")
        assert shared._added > 0 or repeats > 1
        take(f"policy{repeats}", shared)
    for k, v in x._paf().estimates.items():
        take("paf " + k, v)


with warnings.catch_warnings(record=True) as ws:
    warnings.simplefilter("always")
    run()
    records["warnings"] = [(w.category.__name__, str(w.message)) for w in ws]
path = Path(__file__).with_name(Path.cwd().name + "-bits.json")
path.write_text(
    json.dumps(records, indent=1, ensure_ascii=False) + "\n", encoding="utf8", newline="\n"
)
print(len(records) - 1, "records", len(ws), "warnings")
