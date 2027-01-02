"""Limit comparisons to source, documentation and unit tests."""
import tests.docs_impact as impact
git=impact.git
def scoped(*args,**kwargs):
    if args[0]=='diff' and '--' not in args:
        args=(*args,'--','src','docs','tests/unit')
    return git(*args,**kwargs)
impact.git=scoped
raise SystemExit(impact.main())
