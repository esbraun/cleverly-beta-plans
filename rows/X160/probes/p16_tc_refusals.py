"""T12, T13, T16: refusals and validation of targeting_curve / assess_score."""

import warnings

import numpy as np

import cleverly
from _tc import FIT, curve, effect_of, tc_frame

warnings.simplefilter("ignore")
f = tc_frame(600, seed=31)
e = effect_of(f)


def tryit(label, fn):
    try:
        r = fn()
        print(f"| {label} | ok status={getattr(r, 'status', None)} |")
    except Exception as ex:  # noqa: BLE001
        print(f"| {label} | {type(ex).__name__}: {str(ex)[:150]} |")


print("| case | outcome |\n| --- | --- |")
tryit("no score_kind", lambda: e.targeting_curve("S", computed_from=["W1"], random_state=0, **FIT))
tryit("score_kind='internal'", lambda: curve(e, score_kind="internal"))
tryit("computed_from not a modifier (W2)", lambda: curve(e, "S", ("W2",)))
tryit("computed_from omitted", lambda: e.targeting_curve("S", score_kind="external", **FIT))
tryit("score is the outcome", lambda: curve(e, "Y", ("W1",)))
tryit("score column missing", lambda: curve(e, "NOPE", ("W1",)))
g = f.copy(); g.loc[2, "S"] = np.nan
tryit("NaN in score", lambda: curve(effect_of(g)))
g = f.copy(); g["S"] = np.inf * (g.index == 1) + g.S.fillna(0)
tryit("inf in score", lambda: curve(effect_of(g)))
g = f.copy(); g["S"] = g.S.astype(str)
tryit("string score", lambda: curve(effect_of(g)))
g = f.copy(); g["S"] = 1.0
tryit("constant score", lambda: curve(effect_of(g)))
tryit("grid decreasing", lambda: curve(e, grid=[0.5, 0.2, 1.0]))
tryit("grid with 0", lambda: curve(e, grid=[0.0, 0.5, 1.0]))
tryit("grid > 1", lambda: curve(e, grid=[0.5, 1.2]))
tryit("grid without 1", lambda: curve(e, grid=[0.2, 0.5]))
tryit("grid duplicates", lambda: curve(e, grid=[0.2, 0.2, 1.0]))
tryit("grid NaN", lambda: curve(e, grid=[0.2, float('nan'), 1.0]))
tryit("groups edge off grid", lambda: curve(e, groups=[0.25, 1.0]))
tryit("groups=0", lambda: curve(e, groups=0))
tryit("groups=11 (more than grid)", lambda: curve(e, groups=11))
tryit("n_half_samples=1", lambda: curve(e, n_half_samples=1))
tryit("n_half_samples=0", lambda: curve(e, n_half_samples=0))
tryit("n_half_samples=2.5", lambda: curve(e, n_half_samples=2.5))
tryit("alpha=0", lambda: curve(e, alpha=0.0))
tryit("alpha=1.5", lambda: curve(e, alpha=1.5))
tryit("repeats=2", lambda: curve(e, repeats=2))
tryit("compare same column", lambda: curve(e, compare="S", compare_computed_from=["W1"]))
tryit("ATE estimand", lambda: cleverly.CausalStudy(f, design=cleverly.PointTreatment(outcome="Y", treatment="A", adjustment=("W1", "W2"))).identify(cleverly.ATE()).targeting_curve("S", computed_from=["W1"], score_kind="external", **FIT))
tryit("assess_score no score_kind", lambda: e.assess_score("S", computed_from=["W1"], **FIT))
tryit("assess_score scale='ratio'", lambda: e.assess_score("S", computed_from=["W1"], score_kind="external", scale="ratio", **FIT))
# T13: tiny n so a top fraction has constant half-sample draws? q=1/n top row.
