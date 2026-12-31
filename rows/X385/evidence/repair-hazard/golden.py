"""Load the two original source files in memory and repeat the lone failure."""
from pathlib import Path
from importlib.machinery import SourceFileLoader
import subprocess
import sys
import pytest

revision = "f502a4526fe10417bea70ea606877b373c987405"
get_code = SourceFileLoader.get_code
loaded = set()

def original(self, fullname):
    if fullname in ("cleverly.longitudinal.hazard", "cleverly.longitudinal.estimator"):
        path = Path(self.path).resolve().relative_to(Path.cwd()).as_posix()
        data = subprocess.check_output(["git", "show", revision + ":" + path])
        loaded.add(fullname)
        return compile(data, path, "exec")
    return get_code(self, fullname)

SourceFileLoader.get_code = original
from pathlib import Path
import cleverly
print(Path(cleverly.__file__).resolve().relative_to(Path.cwd() / "src").as_posix())

code = pytest.main(["-q", "-n", "0", "--tb=short", "--disable-warnings",
                    "-o", "cache_dir=" + str(Path.cwd().parent / "tmp/pytest"), *sys.argv[1:],
                    "tests/unit/test_hazard_walk_blocks.py::test_the_one_block_fits_are_the_golden_fits"])
print("Original modules", sorted(loaded))
assert len(loaded) == 2
raise SystemExit(code)
