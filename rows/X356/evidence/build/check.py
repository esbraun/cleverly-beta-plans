import sys, os
from pathlib import Path
import cleverly

root = Path(__file__).resolve().parents[5]
tree, name, *args = sys.argv[1:]
assert Path(cleverly.__file__).resolve() == root / tree / "src/cleverly/__init__.py"
print(tree, "src/cleverly/__init__.py", name)
import pytest

raise SystemExit(
    pytest.main(
        [
            "-q",
            "--tb=short",
            "-p",
            "no:cacheprovider",
            "--basetemp=" + str(root / "tmp" / name),
            *args,
        ]
    )
)
