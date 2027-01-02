"""Limit git diff to non-artifact paths on the lean checkout."""
from tests import docs_impact
git = docs_impact.git
def scoped(*args, **kw):
    if args[0] == 'diff':
        args += ('--', '.', ':(exclude)tests/canonical')
    return git(*args, **kw)
docs_impact.git = scoped
raise SystemExit(docs_impact.main())
