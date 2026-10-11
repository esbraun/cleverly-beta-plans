"""Split the estimator-side builders out of the policy oracle module."""

from pathlib import Path

oracle = Path("tests/discrete_law_longitudinal_policy.py")
s = oracle.read_text(encoding="utf-8")


def cut(start_marker: str, end_marker: str) -> str:
    global s
    start = s.index(start_marker)
    end = s.index(end_marker, start)
    block = s[start:end]
    s = s[:start] + s[end:]
    return block


builders_end = cut("def _node_one_density(", "def _density(")
recorded = cut("def recorded_regimen(", "def augmented_frame(")
survival_builder = cut("def survival_regimen(", "def functional_policy_survival(")

s = s.replace(
    "from cleverly.interventions import Stochastic\nfrom cleverly.longitudinal import DynamicRegimen\n\n",
    "",
)
s = s.replace(
    """keyed by label, which :class:`~cleverly.longitudinal.DynamicRegimen` reorders by label.""",
    """keyed by label, which :class:`~cleverly.longitudinal.DynamicRegimen` reorders by label.
That side lives in :mod:`tests.longitudinal_policies`, because an oracle must not import
the library it checks (``tests/unit/test_oracle_independence.py``).""",
)
s = s.replace(
    "\nARM_LABELS = law.ARM_LABELS",
    "\nARM_LABELS = law.ARM_LABELS",
)
# The draw helper stays in the oracle: the estimator-side rule and the oracle share it on
# purpose only through this definition of the randomizer, which is part of the law.
oracle.write_text(s, encoding="utf-8", newline="\n")

side = '''"""The estimator side of :mod:`tests.discrete_law_longitudinal_policy`.

The oracle module states the policies as tables and the parameter as a g-formula, and it
imports nothing from ``cleverly``.  This module turns the same tables into what ``LTMLE`` is
handed: :class:`~cleverly.interventions.Stochastic` nodes inside
:class:`~cleverly.longitudinal.DynamicRegimen` plans.  The end-of-study policies return a
dataframe keyed by label, so the data layer's sorted level order and the tables' raw order
cannot be confused silently.
"""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

import numpy as np
import pandas as pd

from cleverly.interventions import Stochastic
from cleverly.longitudinal import DynamicRegimen

from .discrete_law_longitudinal_policy import (
    _CODE,
    ARM_LABELS,
    PLANS,
    SURVIVAL_Q1,
    SURVIVAL_Q2,
    _draw,
)

__all__ = [
    "policy_node",
    "recorded_regimen",
    "regimen",
    "regimens",
    "survival_regimen",
]


''' + builders_end + recorded + survival_builder
Path("tests/longitudinal_policies.py").write_text(side, encoding="utf-8", newline="\n")
print("ok")
