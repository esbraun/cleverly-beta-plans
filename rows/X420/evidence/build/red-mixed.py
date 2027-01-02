from pathlib import Path
from runpy import run_path
from tempfile import TemporaryDirectory

import cleverly
import pytest

assert Path(cleverly.__file__).resolve() == Path("src/cleverly/__init__.py").resolve()
case = run_path("../tmle/tests/unit/test_level_bound.py")["test_mixed_adaptive_median"]
with (
    TemporaryDirectory() as tmp,
    pytest.raises(pytest.fail.Exception, match="DID NOT RAISE"),
):
    case(Path(tmp))
print("Mixed adaptive regression on BASE failed as expected (DID NOT RAISE)")
