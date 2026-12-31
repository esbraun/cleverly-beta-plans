"""Remove the index adjustment in memory and run the pivot test."""

from pathlib import Path
import sys
import cleverly
from cleverly import _model_scope
import pytest

assert Path(cleverly.__file__).resolve() == Path("src/cleverly/__init__.py").resolve()
path = Path("src/cleverly/_model_scope.py")
source = path.read_text(encoding="utf8")
line = "pivots = result[1][:terms] - 1"
assert source.count(line) == 1
exec(compile(source.replace(line, line[:-4]), str(path), "exec"), vars(_model_scope))
sys.exit(
    pytest.main(
        [
            "-q",
            "--tb=short",
            "tests/unit/test_constant_level.py::test_partition_pivots",
            *sys.argv[1:],
        ]
    )
)
