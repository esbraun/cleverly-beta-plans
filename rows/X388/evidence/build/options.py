"""Cross the four sample options on recovered public fits and their second paths."""

from itertools import product
from pathlib import Path
from time import process_time
import warnings
import numpy as np
import pandas as pd
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly.estimators import TMLE
from cleverly.estimators.serialize import dumps, loads
from cleverly.validation.refute import _msm_reference
from cleverly.exceptions import CapabilityError
from cleverly.msm import MSM, working_model_means
from tests.unit import test_projection_fold_rank as folds


start = process_time()
r = np.random.default_rng(388)
n = 1200
z, w = r.normal(size=(2, n))
a = r.binomial(1, 0.5, n)
y = 0.3 * w + 0.2 * z + a * (0.5 + 0.4 * z) + r.normal(size=n)
ii = np.arange(n)
d = pd.DataFrame(
    dict(
        W=w,
        A=a,
        Y=y,
        S=(ii // 6) % 2,
        g=ii // 6,
        wt=np.where(ii % 13 == 0, 0.0, r.uniform(0.2, 2, n)),
        Delta=r.binomial(1, 0.85, n),
    )
)


def fit(kind, columns, m, s):
    frame = d.assign(V=m + s * z)
    if "delta" in columns:
        frame.loc[frame.Delta == 0, "Y"] = np.nan
    model = {"msm": MSM.linear(modifiers=("V",))} if kind == "msm" else folds.contrast(kind)
    if kind == "log_ratio":
        frame.Y = frame.Y + 6
        model["q_bounds"] = (0.0, 20.0)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return (
            TMLE(
                cross_fit=False,
                simultaneous=False,
                n_bootstrap=3,
                random_state=3,
                outcome_learner=make_pipeline(StandardScaler(), LinearRegression()),
                treatment_learner=make_pipeline(StandardScaler(), LogisticRegression()),
                missingness_learner=make_pipeline(StandardScaler(), LogisticRegression()),
                **model,
            )
            .fit(frame, outcome="Y", treatment="A", covariates=["V", "W", "S"], **columns)
            .single()
        )


out = Path(__file__).with_suffix(".txt")
lines = []


def record(message):
    print(message, flush=True)
    lines.append(message)
    out.write_text("\n".join(lines) + "\n", encoding="utf8", newline="\n")


for kind in ("msm", "difference", "log_ratio"):
    for flags in product([0, 1], repeat=4):
        columns = {
            k: v
            for (k, v), f in zip(
                dict(strata=["S"], id="g", weights="wt", delta="Delta").items(), flags
            )
            if f
        }
        tag = kind + " " + str(flags)
        try:
            ref = fit(kind, columns, 0, 1)
            result = fit(kind, columns, 310, 0.5)
            assert result.bootstrap.n_failed == ref.bootstrap.n_failed == 0
            saved = loads(dumps(result))
            slopes = [name for name in result.estimates if "V" in name]
            assert slopes
            assert ref.estimates.keys() == result.estimates.keys() == saved.estimates.keys()

            def status(e):
                return (
                    e.inference,
                    e.support.label,
                    e.supplies_inference,
                    len(e.deciding or ()),
                    np.isfinite(e.ci).all(),
                )

            for name, e in result.estimates.items():
                assert status(e) == status(saved.estimates[name])
                if name in slopes:
                    assert status(e) == status(ref.estimates[name])
            for name in slopes:
                a1, b = result.estimates[name], ref.estimates[name]
                assert (a1.inference, a1.support.label, a1.supplies_inference) == (
                    b.inference,
                    b.support.label,
                    b.supplies_inference,
                )
                np.testing.assert_allclose(
                    0.5 * np.r_[a1.psi, a1.ci], np.r_[b.psi, b.ci], atol=1e-8, rtol=0
                )
                np.testing.assert_allclose(
                    0.5 * result.bootstrap.draws[name], ref.bootstrap.draws[name], atol=1e-8, rtol=0
                )
                assert saved.estimates[name].psi == a1.psi
                np.testing.assert_array_equal(
                    saved.bootstrap.draws[name], result.bootstrap.draws[name]
                )
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                sweep = saved.diagnostics.truncation_curve(bounds=[saved.config.g_bounds])
                assert (sweep.delta_from_fitted == 0).all()
            if kind == "msm":
                for x in (result, saved):
                    try:
                        working_model_means(x)
                    except CapabilityError:
                        pass
                    else:
                        raise AssertionError("modifier read as constant")
                    refs = [_msm_reference(x, f"msm[{t}]") for t in x.nuisance.msm.terms]
                    assert [item.exact for item in refs] == [False, True, False, True]
            record(tag + " PASS")
        except Exception as exc:
            record(tag + " " + type(exc).__name__ + " " + " ".join(str(exc).split())[:240])
record(f"CPU seconds {process_time() - start}")
