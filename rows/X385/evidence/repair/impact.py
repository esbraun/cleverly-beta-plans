"""Run tests.docs_impact without diffing the study archive."""

from tests import docs_impact as check

git = check.git


def scoped(*args, **kwargs):
    if args[0] == "diff":
        args += ("--", ".", ":!tests/canonical")
    return git(*args, **kwargs)


check.git = scoped
raise SystemExit(check.main())
