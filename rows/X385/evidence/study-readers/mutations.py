"""Inject each mutation at the primary writer output and require the witness to fail."""

from pathlib import Path
from tempfile import TemporaryDirectory
import pytest
import cleverly
from tests.unit import test_study_withheld as witnesses

assert Path(cleverly.__file__).resolve() == Path("src/cleverly/__init__.py").resolve()
original = witnesses._draw
case = witnesses.test_withheld_draw
count = 0
for param in case.pytestmark[0].args[1]:
    for mutation in ("drop", "cover"):

        def mutated(*args):
            primary, other = original(*args)
            if mutation == "drop":
                return [], other
            primary[0]["covered"] = 1
            return primary, other

        with pytest.MonkeyPatch.context() as patch, TemporaryDirectory(dir="../tmp") as directory:
            patch.setattr(witnesses, "_draw", mutated)
            try:
                case(*param.values, patch, Path(directory))
            except AssertionError:
                print(param.id, mutation, "failed as expected")
                count += 1
            else:
                raise AssertionError((param.id, mutation))
print(count, "mutations caught")
