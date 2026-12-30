"""Run tests.docs_impact with explicit Git pathspecs in the lean checkout."""

import sys
from pathlib import Path
from tests import docs_impact as impact

git = impact.git
after = "--after-merge" in sys.argv
if after:
    sys.argv.remove("--after-merge")


def scoped(*args, root=impact.ROOT):
    if after and args[0] == "merge-base":
        return git("rev-parse", "MERGE_HEAD", root=root)
    if args[0] == "diff":
        # Cover all roots, separating canonical metadata from study artifacts.
        names = git("ls-tree", "--name-only", "HEAD", root=root).splitlines()
        paths = [p for p in names if p != "tests"]
        paths.extend(
            "tests/" + p
            for p in git("ls-tree", "--name-only", "HEAD:tests", root=root).splitlines()
            if p != "canonical"
        )
        paths.extend(
            "tests/canonical/" + p
            for p in git("ls-tree", "--name-only", "HEAD:tests/canonical", root=root).splitlines()
            if "." in p
        )
        args = (*args, "--", *paths)
    return git(*args, root=root)


impact.git = scoped
sys.exit(impact.main())
