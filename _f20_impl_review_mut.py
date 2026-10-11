"""Reviewer mutation probes through monkeypatching only (no source edit).

Usage: python _f20_impl_review_mut.py <mutation>
"""

from __future__ import annotations

import sys

import numpy as np
import pytest

import cleverly
import importlib
tmle_module = importlib.import_module("cleverly.estimators.tmle")

assert "cleverly-tmle-beta-f20" in cleverly.__file__

original = tmle_module.natural_course_mean
mutation = sys.argv[1]


def mutated(scaled, targeted, submodel, weights, observed):
    if mutation == "unweighted":
        weights = np.ones_like(np.asarray(weights, dtype=float))
    elif mutation == "complete_mask":
        observed = np.ones_like(np.asarray(observed, dtype=bool))
    return original(scaled, targeted, submodel, weights, observed)


tmle_module.natural_course_mean = mutated
code = pytest.main(
    [
        "-q",
        "-x",
        "-p",
        "no:xdist",
        "-p",
        "no:cacheprovider",
        "tests/unit/test_influence_gateaux_attributable_mar.py",
        "tests/unit/test_attributable_mar_stack.py",
        "tests/unit/test_attributable_mar_capabilities.py",
    ]
)
print("MUTATION", mutation, "exit", code)
