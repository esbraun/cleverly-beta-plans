"""Path-limit the repository's documentation impact command in the lean checkout."""

from pathlib import Path
import cleverly
from tests import docs_impact as d

assert Path(cleverly.__file__).resolve().is_relative_to(Path("src").resolve())
git = d.git


def limited(*args, **kwargs):
    if args[0] in ("diff", "ls-files"):
        args += (
            "--",
            "src",
            "docs",
            "tests/unit",
            "tests/studies",
            "tests/docs_map.py",
            "tests/tiers.py",
            "tests/canonical/recorded-before.md",
        )
    if args[0] == "ls-tree" and "--" not in args:
        args += ("--", "docs", "README.md")
    return git(*args, **kwargs)


d.git = limited
raise SystemExit(
    d.main(
        ["--base", "HEAD", "--worktree", "--body-file", str(Path(__file__).with_name("notes.md"))]
    )
)
