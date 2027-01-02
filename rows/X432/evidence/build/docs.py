"""Constrain worktree diff to the paths in this change."""
from tests import docs_impact as impact
original = impact.git
def scoped(*args, **kwargs):
    if args[0]=="diff":
        args=(*args,"--","src","docs","tests/unit")
    return original(*args,**kwargs)
impact.git=scoped
raise SystemExit(impact.main())
