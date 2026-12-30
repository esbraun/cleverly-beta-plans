"""Compare IEEE values in order within a row. Digest the entire keyed report."""

import hashlib, warnings, sys, struct
from dataclasses import replace
from pathlib import Path
import numpy as np
import cleverly as c
from cleverly.longitudinal import estimator as E
from cleverly.estimators.serialize import dumps, loads
from tests.unit import test_separable_effects_law as sep, test_bootstrap_fast_path as fast
from tests.unit import test_replicate_weights_longitudinal as rw
from tests.unit import test_mtp_tuned_caps as caps
from tests.unit import test_fitted_policy as fitted
from unittest.mock import patch
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "probes"))
from reproduce import make, name, cols, opts, f

warnings.simplefilter("ignore")
print(Path(c.__file__).relative_to(Path.cwd()).as_posix(), flush=True)


def digest(result):
    h = hashlib.sha256()

    def add(x):
        h.update(repr(x).encode() + b"\0")

    for key, est in sorted(result.estimates.items()):
        add((key, est.inference, est.scale, est.support.label, est.supplies_inference))
        h.update(struct.pack(">4d", est.psi, est.plugin_std_error, *est.plugin_interval))
        if est.supplies_inference:
            h.update(struct.pack(">3d", est.std_error, *est.ci))
        if est.influence_curve is not None:
            h.update(np.asarray(est.influence_curve, dtype=">f8").tobytes())
        if est.bootstrap is not None:
            add(est.bootstrap.support.label)
            h.update(struct.pack(">3d", est.bootstrap.std_error, *est.bootstrap.ci))
            h.update(np.asarray(result.bootstrap.draws[key], dtype=">f8").tobytes())
    return h.hexdigest()


def check(tag, result, replay=False):
    code = digest(result)
    saved = loads(dumps(result))
    assert code == digest(saved)
    print(tag, len(result.estimates), code, flush=True)
    if replay:
        for draw in saved.repeats:
            again = E._refit_bound(saved, draw, saved.config.g_bounds)
            assert E._fitted_replay_matches(saved, draw, again), tag


frame = f.assign(w=(np.arange(len(f)) % 7 != 0).astype(float), group=np.arange(len(f)) // 2)
for cls in (E.LTMLE, E.SDR):
    for label in ("switch", "switch vs usual", name):
        plans = {"never": 0, "always": 1, label: (1, 0)}
        for i, extra in enumerate(
            ({}, dict(weights="w"), dict(id="group"), dict(weights="w", id="group"))
        ):
            tag = f"{cls.__name__}/{label}/{i}"
            model = cls(
                plans,
                reference="never",
                restricted_horizons=() if label == name else (2, 3),
                **(opts | dict(simultaneous=True, repeats=2)),
            )
            model._planned_fits(frame, **cols, **extra)
            fit = model.fit(frame, **cols, **extra)
            check(tag, fit, True)
            model._planned_refit(fit.data)
            check(tag + "/refit", model.refit(fit.data))
            if label == name:
                continue
            if Path.cwd().name == "tmle":
                bad = make()
                for fn in (bad.refit, bad._planned_refit, bad._preflight_policies):
                    try:
                        fn(fit.data)
                    except c.exceptions.DataError as exc:
                        assert "Duplicate parameter" in str(exc)
                    else:
                        raise AssertionError(fn)
            boot = cls(plans, reference="never", restricted_horizons=(2, 3), **opts, n_bootstrap=5)
            check(tag + "/boot", boot.fit(frame, **cols, **extra))
    for label in ("switch", "switch vs usual", name):
        for reverse in (False, True):
            plans = (
                {"never": 0, "always": 1, label: (1, 0)}
                if not reverse
                else {"never": 0, label: (1, 0), "always": 1}
            )
            for target in (c.RegimeMean, c.RegimeContrast):
                study = c.CausalStudy(f, design=c.LongitudinalTreatment(**cols))
                q = target(
                    plans, reference="never", restricted_horizons=() if label == name else (2,)
                )
                method = "sdr" if cls == E.SDR else "tmle"
                check(
                    f"{method}/{target.__name__}/{label}/{reverse}",
                    study.estimate(q, method=method, **opts),
                )
    with pytest.MonkeyPatch.context() as mp:
        case = fast._fit(mp, cls.__name__, 2)
        assert case.replicate is not None
        check(cls.__name__ + "/frequency", case.result)
data = sep._data()
check("separable", sep._ltmle(restricted_horizons=(2,)).fit(data))
for label, ref in (
    ("never vs always", "never"),
    (name, "always"),
    ("never vs never", "never"),
    ("always vs Never", "never"),
):
    check(
        "lookalike/" + label,
        E.LTMLE(
            {"never": 0, "always": 1, label: (1, 0)},
            reference=ref,
            restricted_horizons=(2,),
            **opts,
        ).fit(f, **cols),
    )
for target in ("population", "fold_average"):
    sample = caps.lawq.sample(1500, 11)
    check("tuned/" + target, caps._fit(E.LTMLE, [caps._regimen(target)], sample, n_folds=2))
check("fitted", fitted._long_fit([fitted._fitted_regimen(([], []))], caps.lawq.sample(1500, 11)))
for kind in ("jk1", "brr"):
    table, design = getattr(rw, "_" + kind + "_frame")()
    model = rw._ltmle(simultaneous=False)
    model.regimens = {"never": 0, "always": 1, name: (1, 0)}
    model.reference = "never"
    check(kind, model.fit(rw.LongitudinalData.from_frame(table, replicates=design, **rw.KW)))
print("complete")
