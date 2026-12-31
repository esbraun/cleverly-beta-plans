"""Run the docs check against HEAD with an explicit path list on both diffs."""

from pathlib import Path
import cleverly, sys
from tests import docs_impact as impact

assert Path(cleverly.__file__).resolve() == Path.cwd() / "src/cleverly/__init__.py"
original = impact.git


def limited(*args, **kwargs):
    if args[0] == "diff":
        args += (
            "--",
            "src",
            "tests/unit",
            "docs",
            "tests/canonical/recorded-before.md",
        )
    return original(*args, **kwargs)


impact.git = limited
raise SystemExit(
    impact.main(
        [
            "--worktree",
            "--base",
            "HEAD",
            "--body-file",
            str(Path(__file__).with_name("body.md")),
        ]
    )
)
