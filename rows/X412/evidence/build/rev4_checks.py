"""From either tree with src and the tree on PYTHONPATH, pass list, fresh temp and optional --collect-only."""

import os
import sys
from pathlib import Path

import cleverly
import pytest
from tests.tiers import tier_of

assert Path(cleverly.__file__).resolve().is_relative_to(Path.cwd() / "src")
group,temp,*args = sys.argv[1:]
unit = Path("tests/unit")
if group=="static":
    os.environ["CLEVERLY_TEST_TIER"]="static"
    files = sorted(p for p in unit.glob("test_*.py") if tier_of(p)=="static")
elif group=="changed":
    files=[unit/"test_documentation_api.py"]
    if (unit/"test_interval_check.py").exists():
        files.extend([unit/"test_interval_check.py",unit/"test_interval_screen.py"])
else:
    raise ValueError(group)
assert 0<len(files)<=150 and all(p.is_file() for p in files)
assert not Path(temp).exists()
print("Imported src/cleverly",group,len(files),"modules",flush=True)
sys.exit(pytest.main(["-q","--tb=line","--disable-warnings","--durations=4",
                      "-p","no:cacheprovider","--basetemp",temp,*args,*map(str,files)]))
