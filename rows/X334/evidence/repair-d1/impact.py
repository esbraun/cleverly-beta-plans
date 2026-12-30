"""Constrain docs_impact's name and numstat queries to explicit paths."""

from tests import docs_impact

original = docs_impact.git


def scoped(*args, root=docs_impact.ROOT):
    if args[0] == "diff":
        args = (*args, "--", ".", ":(exclude)tests/canonical/**")
        common = original(*args, root=root)
        # Study artifacts never route pages. Include the two edited ledgers.
        return common + original(
            *args[:-2],
            "tests/canonical/recorded-before.md",
            "tests/canonical/clause-bindings.csv",
            root=root,
        )
    return original(*args, root=root)


docs_impact.git = scoped
raise SystemExit(docs_impact.main())
