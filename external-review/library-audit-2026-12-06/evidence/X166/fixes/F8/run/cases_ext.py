"""The X106 D case builder (``cases.py``, copied from plans ``rows/X106/D/evidence/2026-11-25-j2d-recal``)
with the X166-F8 learner choice.

``default="glm"``: the calibration learners (GLM outcome, logistic censoring, linear pseudo-outcome)
with ``treatment_learner=GLM()``, so the binned density alone runs the library's own GLM.  Every case
also passes ``max_memory_bytes=2**60``, so a guard refusal cannot stand in for a measurement (the
budget changes neither the fit nor the counts).  Importing this module patches ``cases.settings`` in
place, so ``grid.py`` and ``rss_gap.py`` reuse the patched module.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import cases  # noqa: E402
from cleverly.learners import GLM  # noqa: E402

_settings = cases.settings


def settings(case):
    if case.get("default") == "glm":
        kw = _settings(dict(case, default=False))
        kw["treatment_learner"] = GLM()
    else:
        kw = _settings(case)
    kw["max_memory_bytes"] = 2**60
    return kw


cases.settings = settings
