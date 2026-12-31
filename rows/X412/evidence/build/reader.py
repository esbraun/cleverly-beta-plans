"""Run the prose advisory per page and restrict the impact diff to the changed directories."""

import sys
from pathlib import Path

import cleverly
from tests import docs_impact as impact, prose

assert Path(cleverly.__file__).resolve().is_relative_to(Path.cwd() / "src")
base = "145084bbcbb9960febbd10caf3a717d89adf3e9f"
git = impact.git


def scoped(*args, **kwargs):
    if args[0] == "diff":
        args += ("--","src","docs","tests/unit","tests/studies","tests/tiers.py","tests/docs_map.py")
    return git(*args,**kwargs)


impact.git = scoped
if len(sys.argv)>1:
    sys.exit(impact.main(["--base",base,"--worktree","--body-file",sys.argv[1]]))
for name in git("diff","--name-only",base,"--","docs").splitlines():
    print(name)
    sys.argv = ["tests.prose","--path",name]
    assert prose.main()==0
