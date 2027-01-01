import sys
from tests import docs_impact as d
git=d.git
def scoped(*args,**kw):
    if args[0] in ("diff","ls-files") and "--" not in args:
        args=(*args,"--","src","docs","tests/unit","tests/canonical/recorded-before.md")
    return git(*args,**kw)
d.git=scoped
sys.exit(d.main())
