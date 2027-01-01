"""Run from the library root. Check the marked rule on fit, saved, replay and bootstrap paths."""

from pathlib import Path
import warnings
import cleverly
from tests.unit.test_static_rr_interval import (
    _frame,
    _fit,
    _expected,
    loads,
    dumps,
    np,
    pd,
    LogisticRegression,
)
from cleverly.sensitivity.missingness import _targeted_tilt, _tilt_targets
from cleverly.inference import interval_reference

assert Path(cleverly.__file__).resolve().is_relative_to(Path("src").resolve())
warnings.simplefilter("ignore")
log = Path(__file__).with_suffix(".txt").open("w", newline="")


def check(e, cluster):
    assert e._static_rr == (not cluster)
    if e.supplies_inference:
        on = not cluster and e.acceleration is not None and 2 * abs(e.acceleration) > e.std_error
        assert e.reads_skew_t == on
        if on:
            np.testing.assert_allclose(e.ci, _expected(e))
        read = interval_reference(e, std_error=e.std_error, influence_curve=e.influence_curve)
        assert read.interval_scale == e.interval_scale
    return e.interval_scale, e.inference, e.support.label


for opt in (
    "plain",
    "row",
    "c",
    "w",
    "v",
    "strata",
    "missing",
    "weighted_missing",
    "weighted_strata",
    "cluster_missing",
):
    d = _frame()
    options = {}
    kw = {}
    if opt in ("row", "c", "cluster_missing"):
        options["id"] = "row" if opt == "row" else "c"
    if opt in ("w", "v") or opt.startswith("weighted"):
        options["weights"] = "v" if opt == "v" else "w"
    if "strata" in opt:
        d = pd.concat([d.assign(S=0), d.assign(S=1)], ignore_index=True)
        options["strata"] = ["S"]
    if "missing" in opt:
        d["R"] = (d.row % 11 != 0).astype(int)
        d.loc[d.R == 0, "Y"] = np.nan
        options["delta"] = "R"
        kw["missingness_learner"] = LogisticRegression()
    for boot in (0, 5):
        try:
            fit = _fit(d, targets=("rr",), options=options, n_bootstrap=boot, **kw)
        except ValueError as exc:
            print(opt, boot, type(exc).__name__, str(exc)[:160], file=log, flush=True)
            continue
        saved = loads(dumps(fit))
        clustered = "id" in options
        for name, e in fit.estimates.items():
            result = check(e, clustered)
            assert result == check(saved[name], clustered)
            np.testing.assert_equal(e.plugin_interval, saved[name].plugin_interval)
            if boot:
                np.testing.assert_equal(e.bootstrap.draws, saved[name].bootstrap.draws)
            print(opt, boot, name, result, file=log, flush=True)
        replay, _ = fit.estimator.retarget(fit.data, fit.repeats[0].nuisance, estimands=("rr",))
        for name, e in replay.items():
            print("replay", name, check(e, clustered), file=log, flush=True)
        if "missing" in opt:
            for gamma in (0.0, 1.0):
                tilted = _targeted_tilt(
                    saved, list(_tilt_targets(saved).values()), gamma, {0.0: 1.0, 1.0: 1.0}
                )["rr"]
                print("tilt", gamma, check(tilted, clustered), file=log, flush=True)
print("complete", file=log)
