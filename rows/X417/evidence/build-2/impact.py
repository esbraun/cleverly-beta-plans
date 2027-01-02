"""Run the docs checker with path-limited worktree discovery."""

import sys
from tests import docs_impact as d

original = d.git


def limited(*args, root):
    if args[0] in ("diff", "ls-files"):
        args = (*args, "--", "src", "docs", "tests/unit")
    return original(*args, root=root)


d.git = limited
raise SystemExit(d.main(["--worktree", "--base", "HEAD", *sys.argv[1:]]))
