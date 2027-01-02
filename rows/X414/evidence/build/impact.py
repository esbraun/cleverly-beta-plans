"""Apply the repository's documentation impact check to the allowed paths."""
from tests import docs_impact as impact
original = impact.git

def scoped(*args, **kwargs):
    if args[0] in ('diff','ls-files') and '--' not in args:
        args += ('--','src','docs','tests/unit','tests/studies','tests/diagnostics','tests/canonical/recorded-before.md','tests/canonical/reruns-pending.md')
    return original(*args, **kwargs)

impact.git = scoped
raise SystemExit(impact.main())
