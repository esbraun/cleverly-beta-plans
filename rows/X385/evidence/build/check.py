"""Run from tmle or base with its src and root first on PYTHONPATH."""
import sys, os
from pathlib import Path
import cleverly
root=Path.cwd()
assert Path(cleverly.__file__).resolve().is_relative_to(root/"src")
print(root.name+"/src/cleverly/__init__.py",flush=True)
import pytest
from time import monotonic
class Progress:
    start=monotonic()
    def pytest_runtest_logreport(self,report):
        if report.failed: print("FAIL",report.nodeid,flush=True)
        if monotonic()-self.start>120:
            print("AT",report.nodeid,flush=True)
            self.start=monotonic()
tag=sys.argv[1]
args=sys.argv[2:]
if tag.startswith("static"):
    os.environ["CLEVERLY_TEST_TIER"]="static"
if args[0].endswith(".list"):
    args=Path(args[0]).read_text().splitlines()+args[1:]
sys.exit(pytest.main(["-q","--disable-warnings","--tb=line","-o","cache_dir="+str(root.parent/"tmp"/("cache"+tag)),"--basetemp="+str(root.parent/"tmp"/tag),*args],plugins=[Progress()]))
