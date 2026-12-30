"""Run the local docs checks, limiting Git reads and avoiding inventory downloads."""

from pathlib import Path
import sys
import cleverly

print(Path(cleverly.__file__).relative_to(Path.cwd()).as_posix(), flush=True)
if sys.argv[1] == "impact":
    from tests import docs_impact as d

    git = d.git

    def scoped(*args, **kw):
        if args[0] == "diff":
            args += ("--", "src", "tests/unit", "docs", "README.md")
        return git(*args, **kw)

    d.git = scoped
    raise SystemExit(d.main(["--worktree", "--base", "HEAD", *sys.argv[2:]]))
from sphinx.application import Sphinx

root = Path.cwd().parent / "tmp"
s = Sphinx(
    "docs",
    "docs",
    str(root / "html"),
    str(root / "doctrees"),
    "html",
    confoverrides={"intersphinx_mapping": {}},
    warningiserror=True,
    keep_going=True,
)
s.build()
raise SystemExit(s.statuscode)
