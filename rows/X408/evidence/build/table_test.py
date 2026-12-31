"""Use base/src and base. Run once with 'base', then once with 'table'."""

import importlib.machinery
import runpy
import sys
import traceback
import warnings
from pathlib import Path
from overlay import original, overlay

assert sys.argv[1] in ("base", "table")
if sys.argv[1] == "table":
    importlib.machinery.SourceFileLoader.get_code = overlay
import cleverly
import cleverly.longitudinal.estimator as E

importlib.machinery.SourceFileLoader.get_code = original
assert Path(cleverly.__file__).resolve().is_relative_to(Path("base/src").resolve())
assert not hasattr(E, "_with_incidence")
warnings.simplefilter("ignore")
test = runpy.run_path("tmle/tests/unit/test_longitudinal_repeats.py")[
    "test_mixed_incidence_table_shows_the_sparse_arms_interval_spread"
]
try:
    test()
except AssertionError as err:
    line = traceback.extract_tb(err.__traceback__)[-1].line
    assert sys.argv[1] == "base" and "std_err" in line
    print("BASE red", line)
else:
    assert sys.argv[1] == "table"
    print("BASE plus table passed")
