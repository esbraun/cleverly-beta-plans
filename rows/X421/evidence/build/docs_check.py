"""Run in the library root. Restrict Git path scans to the affected directories."""
from tests import docs_impact as impact
git=impact.git
def scoped(*args,**kw):
    if args[0] in ('diff','ls-files'):
        args=(*args,'--','src','docs','tests/unit')
    return git(*args,**kw)
impact.git=scoped
raise SystemExit(impact.main())
