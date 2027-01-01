"""Execute the new reader witnesses with base study code. No filesystem changes in base."""

import runpy
from pathlib import Path
from tempfile import TemporaryDirectory
import pytest
import cleverly

assert Path(cleverly.__file__).resolve() == Path("src/cleverly/__init__.py").resolve()
case = runpy.run_path("../tmle/tests/unit/test_study_withheld.py")["test_withheld_draw"]
failed = 0
for param in case.pytestmark[0].args[1]:
    with pytest.MonkeyPatch.context() as patch, TemporaryDirectory(dir="../tmp") as directory:
        try:
            case(*param.values, patch, Path(directory))
        except (RuntimeError, AssertionError, KeyError, cleverly.exceptions.CapabilityError) as exc:
            failed += 1
            print(param.id, type(exc).__name__, str(exc)[:70])
        else:
            raise AssertionError(param.id)
print(failed, "reader witnesses failed on base")
