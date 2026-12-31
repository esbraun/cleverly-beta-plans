"""Run from tmle with the checkout on PYTHONPATH. Keep Git reads path limited."""
from pathlib import Path
from unittest.mock import patch
import sys
import cleverly
from tests import docs_impact,prose
assert Path(cleverly.__file__).resolve().is_relative_to(Path.cwd()/"src")
print("tmle/src/cleverly/__init__.py")
original=docs_impact.git
def scoped(*args,**kwargs):
    if args[0]=="diff" and "--" not in args:
        args=(*args,"--","src","tests/unit","tests/studies","docs")
    return original(*args,**kwargs)
with patch.object(docs_impact,"git",scoped):
    result=docs_impact.main(["--base","HEAD","--worktree","--body-file",str(Path(__file__).resolve().parents[2]/"build-report.md")])
print("impact exit",result)
for path in original("diff","--name-only","HEAD","--","docs").splitlines():
    sys.argv=["tests.prose","--path",path]
    print(path,prose.main())
