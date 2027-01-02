"""Use the repository checker with explicit path limits on Git operations."""
import sys
from tests import docs_impact as impact
original = impact.git
def scoped(*args, **kw):
    if args[0] in ("diff", "ls-files"):
        args += ("--", "src", "docs", "tests/unit")
    return original(*args, **kw)
impact.git = scoped
sys.exit(impact.main())
