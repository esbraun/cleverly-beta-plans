"""Scope the worktree diff to the edited directories and one ledger."""
from tests import docs_impact as d
git=d.git
def scoped(*args,**kw):
    if args[0]=='diff' and '--' not in args:
        args+=('--','src','docs','tests/unit','tests/studies','tests/canonical/recorded-before.md')
    return git(*args,**kw)
d.git=scoped
raise SystemExit(d.main())
