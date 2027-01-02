"""Restrict the worktree diff to source, documentation and the named ledger."""
from tests import docs_impact as d
git=d.git
def scoped(*args,**kw):
    if args[0] in ("diff","ls-files"):
        args=(*args,"--","src","docs","tests/unit","tests/studies","tests/docs_map.py","tests/tiers.py","tests/canonical/recorded-before.md")
    return git(*args,**kw)
d.git=scoped
raise SystemExit(d.main())
