"""Exercise label validation on first and later routes and verify continued ownership."""

from pathlib import Path
import warnings, sys
from unittest.mock import patch
import numpy as np
import cleverly as c
from cleverly.exceptions import DataError
from cleverly.longitudinal import estimator as E
from cleverly.estimators.serialize import loads, dumps
from tests.unit import test_bootstrap_fast_path as fast, test_replicate_weights_longitudinal as rw
from tests.unit import test_separable_effects_law as sep
from sklearn.linear_model import LinearRegression, LogisticRegression

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "probes"))
from reproduce import cols, opts, f, name

warnings.simplefilter("ignore")
print(Path(c.__file__).relative_to(Path.cwd()).as_posix())
calls = 0


def reject(run, *args, **kwargs):
    global calls
    try:
        run(*args, **kwargs)
    except DataError as err:
        assert "Duplicate parameter" in str(err) and err.refusal.reason == "invalid_declaration", (
            err
        )
        calls += 1
    else:
        raise AssertionError(run)


bad = {"never": 0, "always": 1, name: (1, 0)}
print("missing outcome cells", int(f[["Y1", "Y2"]].isna().sum().sum()))
for cls in (E.LTMLE, E.SDR):
    for panel in (f, f.dropna(), f.dropna().assign(Y1=0, Y2=0)):
        frame = panel.assign(
            w=(np.arange(len(panel)) % 7 != 0).astype(float), group=np.arange(len(panel)) // 2
        )
        for extra in ({}, dict(weights="w"), dict(id="group"), dict(weights="w", id="group")):
            data = rw.LongitudinalData.from_frame(frame, **cols, **extra)
            study = c.CausalStudy(
                frame,
                design=c.LongitudinalTreatment(
                    **cols, cluster=extra.get("id"), weights=extra.get("weights")
                ),
            )
            with (
                patch.object(LinearRegression, "fit", side_effect=AssertionError),
                patch.object(LogisticRegression, "fit", side_effect=AssertionError),
            ):
                for options in (dict(n_bootstrap=5), dict(repeats=2)):
                    m = cls(bad, restricted_horizons=(2, 3), **opts, **options)
                    for fn in (
                        m.fit,
                        m._planned_fits,
                        m.refit,
                        m._planned_refit,
                        m._preflight_policies,
                    ):
                        reject(fn, data)
                for target in (c.RegimeMean, c.RegimeContrast):
                    q = target(bad, reference="never", restricted_horizons=(2,))
                    for fn in (study.estimate, study.planned_fits):
                        reject(fn, q, method="sdr" if cls == E.SDR else "tmle", **opts)
    print(cls.__name__, "cumulative early errors", calls, flush=True)
    m = fast._estimator(cls.__name__, 2)
    p = m.regimens
    p["high vs low"] = p.pop("switch")
    with patch.object(E, "run_index_bootstrap", wraps=E.run_index_bootstrap) as run:
        r = m.fit(
            fast._frame(2), **fast.law_.roles(fast.K, 2), **fast.law_.probability_columns(fast.K, 2)
        )
        assert run.called
        saved = loads(dumps(r))
        for k, value in r.estimates.items():
            assert saved.estimates[k].psi == value.psi
            np.testing.assert_array_equal(r.bootstrap.draws[k], saved.bootstrap.draws[k])
        print(cls.__name__, "fast bootstrap", len(saved.estimates), "estimates", flush=True)
table, design = rw._brr_frame(L=8, per=20)
data = rw.LongitudinalData.from_frame(
    table, replicates=rw.ReplicateDesign(design.columns, "BRR", strata="st"), **rw.KW
)
m = rw._ltmle(n_folds=5, repeats=2, simultaneous=False)
m.regimens = bad
m.reference = "never"
m._planned_fits(data)
held = loads(dumps(m.fit(data)))
again = m.refit(held.data)
for k, value in held.estimates.items():
    assert value.replicate is not None and again.estimates[k].replicate is not None
    assert value.psi == again.estimates[k].psi
print("BRR strata and weights, repeats and saved refit", len(held.estimates))
data = sep._data()
for model in (
    sep._ltmle(regimens={1: 0, "1": sep.SEPARABLE}),
    sep._ltmle(regimens={"never": 0, "always": 1, name: sep.SEPARABLE}, restricted_horizons=(2,)),
):
    for fn in (model._planned_fits, model.fit, model._planned_refit, model.refit):
        reject(fn, data)
from dataclasses import replace

dup = replace(data, cause_labels=("same", "same"))
m = sep._ltmle(regimens={"never": 0})
for fn in (m._planned_fits, m.fit, m._planned_refit, m.refit, m._preflight_policies):
    reject(fn, dup)
print("all early errors", calls)
