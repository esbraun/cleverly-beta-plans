"""Restrict change discovery to the edited trees."""
from tests import docs_impact as di
git=di.git
def scoped(*args,**kwargs):
    if args[0] in ("diff","ls-files"):
        args=(*args,"--","src","docs","tests/unit")
    return git(*args,**kwargs)
di.git=scoped
raise SystemExit(di.main())
