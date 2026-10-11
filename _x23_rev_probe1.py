"""X23 implementation review probes (reviewer-owned; never commit)."""

from __future__ import annotations

import sys
import traceback
import warnings

import numpy as np
import pytest

warnings.simplefilter("ignore")

import cleverly

print("cleverly from", cleverly.__file__)

import cleverly.estimators._nuisance as nm
from tests.unit import test_composite_missing_data as T

which = sys.argv[1]


def run(name, fn):
    mp = pytest.MonkeyPatch()
    try:
        fn(mp)
        print(name, "PASSED")
    except Exception as exc:  # noqa: BLE001
        print(name, "FAILED:", type(exc).__name__, (str(exc).splitlines() or [""])[0][:200])
    finally:
        mp.undo()


if which == "mask_response":
    # Mutation: the response mechanism trains on every row (no Delta_A mask).
    original = nm.cross_fit_companion

    def mutated(learner, design, target, *args, **kwargs):
        if kwargs.get("classes") is None and kwargs.get("task") == "classification":
            keys = set(kwargs.get("predict_designs", {}))
            if any(str(k).startswith("arm") or "arm" in str(k) for k in keys) and kwargs.get(
                "fit_mask"
            ) is not None:
                kwargs = {**kwargs, "fit_mask": None}
        return original(learner, design, target, *args, **kwargs)

    nm.cross_fit_companion = mutated
    for key in T.LAWS:
        for guard in (None, ("Q", "g")):
            run(f"E11[{key},{guard}]", lambda mp: T.test_e11_the_fill_value_of_an_unrecorded_row_changes_nothing(mp, key, guard))
        run(f"E8[{key}]", lambda mp: T.test_e8_the_treatment_factor_is_fitted_on_the_recorded_rows(mp, key))

elif which == "mask_outcome":
    # Mutation: the outcome regression trains on observed rows including unrecorded ones.
    original = nm.cross_fit_companion

    def mutated(learner, design, target, *args, **kwargs):
        mask = kwargs.get("fit_mask")
        if kwargs.get("companion_designs") is not None and mask is not None and kwargs.get("classes") is None:
            pass
        return original(learner, design, target, *args, **kwargs)

    # Directly patch the property used for the outcome mask: recorded -> all rows in the
    # outcome fit only is hard to isolate, so instead widen via treatment_design fill and
    # observed mask: emulate by dropping the recorded factor of the outcome mask.
    orig_fit = nm.fit_nuisances

    def fit(data, *a, **k):
        orig_cf = nm.cross_fit_companion

        def cf(learner, design, target, *aa, **kk):
            m = kk.get("fit_mask")
            if m is not None and kk.get("classes") is None and np.array_equal(
                np.asarray(m), np.asarray(data.observed) & data.treatment_recorded
            ) and data.has_missing_treatment:
                kk = {**kk, "fit_mask": np.asarray(data.observed)}
                HITS.append(1)
            return orig_cf(learner, design, target, *aa, **kk)

        nm.cross_fit_companion = cf
        try:
            return orig_fit(data, *a, **k)
        finally:
            nm.cross_fit_companion = orig_cf

    HITS = []
    nm.fit_nuisances = fit
    import cleverly.estimators.tmle as tm

    tm.fit_nuisances = fit
    for key in T.LAWS:
        for guard in (None, ("Q", "g")):
            run(f"E11[{key},{guard}]", lambda mp: T.test_e11_the_fill_value_of_an_unrecorded_row_changes_nothing(mp, key, guard))
            print("hits", len(HITS))

elif which == "both_guard_reference":
    # The plan's E18 at the primary guard ("Q","g") under both drifts (both tilts live).
    from tests import discrete_law_composite as dl
    T._TILTS[("Q", "g")] = ("g", "Q_r", "Q")

    for key in T.LAWS:
        law = dl.LAWS[key]
        frame = T._live_frame(law, 1200, 11)
        mu = 1.0 - law.q
        for guard in (("Q", "g"),):
            result = T._oracle_fit(
                key,
                frame=frame,
                guard=guard,
                mu=mu,
                drift_mechanism=True,
                estimands=("ey0", "ey1") if law.k == 2 else ("ey",),
                max_outer=200,
            )
            print(key, guard, "exit", result.extra.get("drtmle"))
            for column, label in enumerate(law.labels):
                psi, curve, moved = T._one_arm(
                    frame, law, column, mu=mu, g_cond=law.wrong_g, recorded=law.wrong_recorded,
                    guard=guard, rounds=400,
                )
                name = f"ey{int(label)}" if law.k == 2 else f"ey[{label}]"
                est = result.estimates[name]
                print(
                    f"  {name}: pkg {est.psi:.8f} ref {psi:.8f} gap {abs(est.psi - psi):.2e} "
                    f"curve gap {np.max(np.abs(np.asarray(est.influence_curve) - curve)):.2e} moved {moved}"
                )

elif which == "both_guard_diag":
    from tests import discrete_law_composite as dl

    T._TILTS[("Q", "g")] = ("g", "Q_r", "Q")
    for key in T.LAWS:
        law = dl.LAWS[key]
        frame = T._live_frame(law, 1200, 11)
        mu = 1.0 - law.q
        result = T._oracle_fit(
            key, frame=frame, guard=("Q", "g"), mu=mu, drift_mechanism=True,
            estimands=("ey0", "ey1") if law.k == 2 else ("ey",), max_outer=int(sys.argv[2]),
        )
        fl = result.repeats[0].fluctuations["mean"]
        print(key, "fluct attrs:", {a: getattr(fl, a) for a in ("exit_reason", "converged", "rounds", "iterations") if hasattr(fl, a)})
        chk = result.diagnostics.corrections()
        df = chk.to_frame() if hasattr(chk, "to_frame") else None
        print(chk.passed)
        print(df.to_string() if df is not None else chk)
        print(result.diagnostics.score_equations().to_frame().to_string())

elif which == "ref_scores":
    # Re-run the reference one arm at a time and report its final scores and round count.
    from tests import discrete_law_composite as dl
    from scipy.special import expit, logit
    T._TILTS[("Q", "g")] = ("g", "Q_r", "Q")
    calls = []
    orig_tilt = T._tilt

    def tilt(response, offset, covariate, rows):
        eps = orig_tilt(response, offset, covariate, rows)
        calls.append(eps)
        return eps

    T._tilt = tilt
    for key in T.LAWS:
        law = dl.LAWS[key]
        frame = T._live_frame(law, 1200, 11)
        mu = 1.0 - law.q
        for column, label in enumerate(law.labels):
            for rounds in (50, 200, 400, 1000):
                calls.clear()
                psi, curve, moved = T._one_arm(frame, law, column, mu=mu, g_cond=law.wrong_g,
                                               recorded=law.wrong_recorded, guard=("Q", "g"), rounds=rounds)
                print(key, label, rounds, f"psi {psi:.8f}", "tilts", len(calls), "last eps", [f"{e:.1e}" for e in calls[-3:]])

elif which == "pkg_path":
    from tests import discrete_law_composite as dl
    law = dl.LAWS["three"]
    frame = T._live_frame(law, 1200, 11)
    mu = 1.0 - law.q
    for cap in (5, 10, 24, 50, 100, 200, 400):
        result = T._oracle_fit("three", frame=frame, guard=("Q", "g"), mu=mu, drift_mechanism=True,
                               estimands=("ey",), max_outer=cap)
        fl = result.repeats[0].fluctuations["mean"]
        print(cap, {k: round(v.psi, 6) for k, v in result.estimates.items()}, getattr(fl.reduction, "exit_reason", None))
