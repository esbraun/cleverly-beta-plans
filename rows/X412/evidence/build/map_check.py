"""Exercise the existing map readers with both new modules in the input."""

from pathlib import Path

import cleverly
from tests.tiers import tier_of
from tests.unit.test_docs_map import AREAS, INTERNAL, TRACKED, dead_globs, unmapped

assert Path(cleverly.__file__).resolve().is_relative_to(Path.cwd() / "src")
modules = ("src/cleverly/_interval.py", "src/cleverly/validation/interval_check.py")
assert all(Path(path).is_file() for path in modules)
print("Dead globs in tracked list", dead_globs(TRACKED, AREAS, INTERNAL))
files = (*TRACKED, *modules)
print("Dead globs with both modules", dead_globs(files, AREAS, INTERNAL))
print("Unmapped paths with both modules", unmapped(files, AREAS, INTERNAL))
print("Tier", tier_of(Path("tests/unit/test_interval_check.py")))
assert not dead_globs(files, AREAS, INTERNAL)
assert not unmapped(files, AREAS, INTERNAL)
