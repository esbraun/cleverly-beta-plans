"""Run from tmle. Keep all Git diffs on changed source paths only."""

from pathlib import Path
import sys
from tests import docs_impact
import cleverly

assert Path(cleverly.__file__).resolve().is_relative_to(Path("src").resolve())
real = docs_impact.git


def scoped(*args, **kw):
    if args[0] == "diff":
        args = (*args, "--", "src", "tests/unit", "docs")
    return real(*args, **kw)


docs_impact.git = scoped
page = Path("docs/technical-reference/longitudinal-tmle.md").read_text(encoding="utf8")
code = (
    page.split("### When every follower has had an event")[1]
    .split("```python")[1]
    .split("```")[0]
)
exec(code)
print("Earlier visit example passed")
sys.exit(
    docs_impact.main(
        [
            "--worktree",
            "--base",
            "HEAD",
            "--body-file",
            str(Path(__file__).with_name("body.md")),
        ]
    )
)
