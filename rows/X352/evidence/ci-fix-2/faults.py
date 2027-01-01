"""Run the patched assertions from source, changing a single refit at a time."""

import inspect
import textwrap
from collections import Counter
from unittest.mock import patch

import numpy as np
import pandas as pd
from scipy.stats import norm, t

from tests.unit import test_mediation_static_design as design
from tests.unit.test_skew_interval import by_hand

test = design.test_the_static_engine_still_reproduces_the_committed_primary_fits
study = design.study
primary_rows = study.primary_rows
fits, captured = {}, {}


def capture(result, scenario, replicate, n, record):
    label = {"S": "iie", "S0": "nie"}[scenario]
    e = result[label]
    fits[scenario, replicate] = e
    rows = primary_rows(result, scenario, replicate, n, record)
    captured[scenario, replicate] = pd.DataFrame(rows)
    return rows


# Run the actual test once per law and retain its six fitted curves.
with patch.object(study, "primary_rows", capture):
    for scenario in ("S", "S0"):
        test(scenario)
assert len(fits) == 6
# Replay the exact loop body from alignment onward on copies of the fitted rows.

source = inspect.getsource(test)
body = textwrap.dedent(source[source.index("        refit = refit.set_index") :])
marker = "np.testing.assert_allclose("
body = body.replace(
    marker, "plant(refit, expected, indirect, fault, e, lo, hi, bounds)\n" + marker, 1
)
extra = (
    'assert refit.loc[indirect, ["ci_lower", "ci_upper"]].mean() < refit.at[indirect, "estimate"]'
)
checks = [compile(body + "\n" + line, "assertions", "exec") for line in ("", extra)]
columns = ["estimate", "std_error", "ci_lower", "ci_upper"]
committed = pd.read_parquet(study.STUDY.artifacts / "replicates.parquet")
committed = committed[committed.implementation == study.STUDY.implementation]


def plant(rows, old, name, fault, e, lo, hi, bounds):
    lower, upper = old.loc[name, bounds]
    delta = hi - lo - (upper - lower)
    np.testing.assert_allclose(
        [lower, upper],
        e.psi + np.array([-1, 1]) * norm.ppf(0.975) * e.std_error,
        rtol=1e-9,
        atol=1e-12,
    )
    if fault == "other":
        rows.at[rows.index.drop(name)[0], "ci_lower"] += 0.001
    elif fault in columns[:2]:
        rows.at[name, fault] += 0.001
    elif fault == "old":
        rows.loc[name, bounds] = [lower, upper]
    elif fault == "upper_only":
        rows.loc[name, bounds] = [lower, upper + delta]
    elif fault == "reverse_skew":
        rows.loc[name, bounds] = [2 * e.psi - hi, 2 * e.psi - lo]
    elif fault == "symmetric_t":
        rows.loc[name, bounds] = (
            e.psi + np.array([-1, 1]) * t.ppf(0.975, e.effective_df) * e.std_error
        )


totals = Counter()
for (scenario, replicate), e in fits.items():
    expected = committed[(committed.scenario == scenario) & (committed.replicate == replicate)]
    label = {"S": "iie", "S0": "nie"}[scenario]
    refit = captured[scenario, replicate]
    bounds = columns[-2:]
    lo, hi = by_hand(e.influence_curve, e.psi)
    np.testing.assert_allclose(
        refit.set_index("estimand").loc[label, bounds], [lo, hi], rtol=1e-9, atol=1e-12
    )
    assert e.acceleration < 0
    print(scenario, replicate, "acceleration", e.acceleration, "limits", lo, hi)

    for fault in [
        "clean",
        "other",
        *columns[:2],
        "old",
        "upper_only",
        "reverse_skew",
        "symmetric_t",
    ]:
        for i, code in enumerate(checks):
            scope = dict(globals(), refit=refit.copy(), expected=expected.copy())
            try:
                exec(code, scope)
            except AssertionError as exc:
                if exc.__traceback__.tb_next.tb_frame.f_code is not code:
                    raise
                passed = False
            else:
                passed = True
            totals[fault, i] += passed
            assert passed == (
                fault == "clean"
                or (i == 0 and fault in {"upper_only", "reverse_skew", "symmetric_t"})
            )
for fault in dict.fromkeys(k[0] for k in totals):
    print(fault, "passes patched / added", totals[fault, 0], totals[fault, 1])
