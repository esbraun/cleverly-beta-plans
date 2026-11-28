"""The D recal case builder (``../2026-11-25-j2d-recal/cases.py``) plus two changes.

``default="treatment"``: the calibration learners (GLM outcome, logistic censoring, linear
pseudo-outcome) with the treatment learner left to the default library, so the binned density
alone runs the default library.  Every case also passes ``max_memory_bytes=2**60``, so a guard
refusal on a loaded runner cannot stand in for a measurement (the budget changes neither the fit
nor the counts).  Importing this module patches ``cases.settings`` in place, so ``grid.py`` and
``rss_gap.py`` reuse the patched module.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
RECAL = os.path.join(HERE, "..", "2026-11-25-j2d-recal")
sys.path.insert(0, RECAL)

import cases  # noqa: E402

_settings = cases.settings


def settings(case):
    if case.get("default") == "treatment":
        kw = _settings(dict(case, default=False))
        kw.pop("treatment_learner", None)
    else:
        kw = _settings(case)
    kw["max_memory_bytes"] = 2**60
    return kw


cases.settings = settings
