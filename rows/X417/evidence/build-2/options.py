"""Check both fitted paths, serialization, bootstrap and bound re-targeting."""

import inspect, runpy, warnings
import numpy as np
from cleverly.estimators.serialize import dumps, loads
from cleverly.longitudinal.estimator import _refit_bound, _fitted_replay_matches
from cleverly.longitudinal import LongitudinalData
from cleverly import ReplicateDesign
import hashlib

tests = runpy.run_path("../tmle/tests/unit/test_constant_level.py")


def configured(frame, option):
    d = frame.copy()
    fields = {}
    if option == "cluster":
        d["id"] = d.index // 5
        fields["id"] = "id"
    elif option == "weighted":
        d["wt"] = 1.0 + d.index % 3
        d.loc[0, "wt"] = 0.0
        fields["weights"] = "wt"
    elif option == "missing":
        d["obs"] = (d.index % 11 != 0).astype(int)
        d.loc[d.obs == 0, "Y"] = np.nan
        fields["censoring"] = ["obs"]
    return d, fields


def fit(est, d, **fields):
    if option == "strata":
        from tests.unit.test_replicate_weights import _jkn

        psu = np.arange(len(d)) % 32
        d["stratum"] = psu // 2
        d["wt"] = 1.0
        names = tuple(f"jk{i}" for i in range(32))
        d[list(names)] = _jkn(psu, psu // 2)
        design = ReplicateDesign(names, "JKn", strata="stratum")
        panel = LongitudinalData.from_frame(
            d, **fields, weights="wt", replicates=design
        )
        return est.fit(panel)
    return est.fit(d, **fields)


def status(r):
    return [(k, e.inference, e.supplies_inference) for k, e in r.estimates.items()]


def digest(r):
    h = hashlib.sha256()
    for k, e in r.estimates.items():
        h.update(np.asarray([e.psi, e.variance]).tobytes())
    return h.hexdigest()


for name, args in [
    ("part_scale", (0, 1e-15)),
    ("single_precision_lines", ()),
    ("rare_claims", (0,)),
]:
    source = inspect.getsource(tests["test_" + name])
    src = source[source.index("def test_") :].split("    assert ")[0]
    frame = "d" if name == "part_scale" else "data"
    src = src.replace(
        "    result = LTMLE(",
        f"    {frame}, fields = configured({frame}, option)\n    result = LTMLE(",
    )
    src = src.replace(
        "n_folds=1,",
        "n_folds=5 if option=='repeats' else 1, repeats=3 if option=='repeats' else 1, n_bootstrap=10 if boot else 0, censoring_learner=LogisticRegression(),",
    )
    src = src.replace('weights="weight" if order else None,', "").replace(
        'outcome="Y"', 'outcome="Y", **fields'
    )
    src = src.replace("result = LTMLE(", "result = fit(LTMLE(").replace(").fit(", "),")
    for option in ["plain", "weighted", "cluster", "missing", "repeats", "strata"]:
        for boot in [False, True] if option not in ("repeats", "strata") else [False]:
            ns = tests | globals()
            exec(src + "    return result\n", ns)
            with warnings.catch_warnings(record=True) as alerts:
                try:
                    r = ns["test_" + name](*args)
                    saved = loads(dumps(r))
                    assert status(saved) == status(r) and digest(saved) == digest(r)
                    if boot:
                        assert r.bootstrap.n_failed == 0
                    for draw in saved.repeats:
                        replay = _refit_bound(saved, draw, saved.config.g_bounds)
                        assert _fitted_replay_matches(saved, draw, replay), (
                            status(replay),
                            status(saved),
                        )
                    print(
                        name,
                        option,
                        boot,
                        "ok",
                        digest(r),
                        [k for k, s, shown in status(r) if not shown],
                        flush=True,
                    )
                except Exception as exc:
                    print(
                        name,
                        option,
                        boot,
                        type(exc).__name__,
                        str(exc)[:175],
                        flush=True,
                    )
