"""Restrict the worktree comparison to the paths in this change."""
from tests import docs_impact as d
original=d.git
def scoped(*args,**kwargs):
    if args[0] in ("diff","ls-files"):
        args=(*args,"--","docs/development/testing-strategy.md","docs/development/pull-requests.md","tests/unit","tests/studies","tests/docs_map.py","tests/tiers.py","tests/canonical/recorded-before.md","docs/technical-reference/point-treatment-tmle.md")
    return original(*args,**kwargs)
d.git=scoped
raise SystemExit(d.main(["--base","HEAD","--worktree"]))
