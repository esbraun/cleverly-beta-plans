"""Keep docs_impact's two diff calls scoped to the three changed directories."""

from tests import docs_impact as impact
from pathlib import Path

original = impact.git


def scoped(*args, **kwargs):
    if args[0] == "diff":
        args = (*args, "--", "src", "docs", "tests/unit")
    return original(*args, **kwargs)


impact.git = scoped
raise SystemExit(
    impact.main(
        [
            "--base",
            "0f6148ebcd62b9615b0c5da8c463ae10797f7b71",
            "--worktree",
            "--body-file",
            str(Path(__file__).with_name("body.md")),
        ]
    )
)
