"""Restrict the impact command's Git queries to the changed areas."""
from tests import docs_impact as impact
git = impact.git
def scoped(*args,**kwargs):
    if args[0] in ("diff","ls-files") and "--" not in args:
        args += ("--","src","docs","tests/unit","tests/studies","tests/tiers.py","tests/docs_map.py")
    return git(*args,**kwargs)
impact.git=scoped
raise SystemExit(impact.main(["--base","HEAD","--worktree"]))
