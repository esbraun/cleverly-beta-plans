"""The X106 D case builder (``cases.py``, copied from X142 part H's runner) with X142 part I-b's
table-free treatment learner.

``density="tablefree"``: ``treatment_learner=PooledHazardLogistic()``, the binned density with its
bin indicators, fitted without the pooled hazard table.  ``density="tablefree_index"``:
``PooledHazardLogistic(bin_design="index")``, the same with the bin index alone.  Every other case is
part H's (the X166-F8 ``default="glm"`` choice included).  Every case passes
``max_memory_bytes=2**60``, so a guard refusal cannot stand in for a measurement (the budget changes
neither the fit nor the counts).  Importing this module patches ``cases.settings`` in place, so
``grid.py`` and ``rss_gap.py`` reuse the patched module.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import cases  # noqa: E402
from cleverly.learners import GLM, PooledHazardLogistic  # noqa: E402

_settings = cases.settings
TABLE_FREE = {"tablefree": None, "tablefree_index": "index"}


def settings(case):
    if case.get("density") in TABLE_FREE:
        kw = _settings(dict(case, density="binned"))
        kw["treatment_learner"] = PooledHazardLogistic(bin_design=TABLE_FREE[case["density"]])
    elif case.get("default") == "glm":
        kw = _settings(dict(case, default=False))
        kw["treatment_learner"] = GLM()
    else:
        kw = _settings(case)
    kw["max_memory_bytes"] = 2**60
    return kw


cases.settings = settings
