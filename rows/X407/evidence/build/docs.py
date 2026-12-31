"""Offline equivalents of the docs gates, with path-limited Git reads."""
import sys
from pathlib import Path
import cleverly
assert Path(cleverly.__file__).resolve().parents[2] == Path.cwd()
if sys.argv[1] == "impact":
    from tests import docs_impact as impact
    git = impact.git
    def scoped(*args, **kw):
        if args[0] == "diff":
            args += ("--", "src", "tests/unit", "docs")
        return git(*args, **kw)
    impact.git = scoped
    sys.exit(impact.main(["--base","HEAD","--worktree",*sys.argv[2:]]))
if sys.argv[1] == "example":
    text = Path("docs/user-guide/longitudinal-plans.md").read_text(encoding="utf8")
    exec(text.split("### Change the odds at one visit")[1].split("```python")[1].split("```")[0])
    for key, estimate in mixed.estimates.items():
        print(key, estimate.psi, estimate.inference, estimate.support.label)
else:
    from sphinx.application import Sphinx
    app = Sphinx("docs","docs","../tmp/html","../tmp/doctrees","html",
        confoverrides={"intersphinx_mapping":{}},warningiserror=True,keep_going=True)
    app.build()
    sys.exit(app.statuscode)

