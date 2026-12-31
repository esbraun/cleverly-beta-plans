"""Restrict both diff invocations to relevant paths in this lean checkout."""
import cleverly
from pathlib import Path
assert Path(cleverly.__file__).is_relative_to(Path.cwd())
from tests import docs_impact as impact
git=impact.git
def scoped(*args,**kwargs):
    if args[0]=="diff" and "--" not in args:
        args=(*args,"--","src","docs","tests/unit","tests/studies","tests/canonical/reruns-pending.md","tests/canonical/recorded-before.md")
    return git(*args,**kwargs)
impact.git=scoped
import sys
sys.exit(impact.main(["--worktree","--base","828d34e378617422fb54aac05e9e1abad44c9dc0",*sys.argv[1:]]))
