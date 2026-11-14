"""Bitwise check of the candidate against the frozen baseline code (X106 E1, evidence only).

frozen_reference_tests.py is the fast-suite test file at cleverly-tmle 2c0de296, which held a
verbatim copy of _RLoss and select_working_model at ace81996 (_ReferenceRLoss,
_reference_select). This script runs those tests against the candidate on PYTHONPATH, then
compares the candidate with the frozen copy on captured selection calls (pickled argument
tuples of select_working_model from a public fit), field by field with exact equality.

Usage: PYTHONPATH=<candidate>/src python frozen_reference_check.py [calls.pkl ...]
"""

import pathlib
import pickle
import sys

import numpy as np
import pytest

here = pathlib.Path(__file__).resolve().parent
code = pytest.main(["-q", "-p", "no:cacheprovider", str(here / "frozen_reference_tests.py")])
sys.path.insert(0, str(here))
import frozen_reference_tests as frozen  # noqa: E402

import cleverly.estimators.atmle as atmle  # noqa: E402

print("candidate module:", atmle.__file__)
failures = int(code != 0)
for path in sys.argv[1:]:
    for i, call in enumerate(pickle.load(open(path, "rb"))):
        shipped = atmle.select_working_model(*call)
        reference = frozen._reference_select(*call)
        same = (
            shipped.penalty == reference.penalty
            and shipped.kkt == reference.kkt
            and all(np.array_equal(getattr(shipped, f), getattr(reference, f)) for f in ("selected", "coef", "grid", "risk"))
        )
        failures += not same
        print(f"{path} call {i} shape {call[0].shape} bitwise {same}")
print("FAILURES", failures)
sys.exit(1 if failures else 0)
