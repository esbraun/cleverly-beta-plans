from tests import docs_impact as module
import sys
git=module.git
def scoped(*args,**kw):
    if args[0]=="diff":
        args=(*args,"--","src","tests/unit","docs","tests/canonical/recorded-before.md")
    return git(*args,**kw)
module.git=scoped
sys.exit(module.main())
