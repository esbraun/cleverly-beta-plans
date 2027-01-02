import inspect
from pathlib import Path
from tempfile import TemporaryDirectory

import pytest
from cleverly.inference import results
from tests.unit.test_level_bound import test_mixed_adaptive_median

f = results.transform_estimate
old = f.__code__
source = inspect.getsource(f).replace("if estimate._pooled:", "if False:")
namespace = {}
exec("from __future__ import annotations\n" + source, f.__globals__, namespace)  # noqa: S102
with TemporaryDirectory() as root:
    try:
        f.__code__ = namespace[f.__name__].__code__
        with pytest.raises(pytest.fail.Exception, match="DID NOT RAISE"):
            test_mixed_adaptive_median(Path(root))
        print("Without the pooling guard the mixed adaptive case failed as expected")
    finally:
        f.__code__ = old
    test_mixed_adaptive_median(Path(root))
    print("Restored mixed adaptive case passed")
