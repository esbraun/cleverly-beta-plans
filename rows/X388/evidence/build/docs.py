"""Use the installed Sphinx with external inventory downloads disabled."""

from sphinx.application import Sphinx
from pathlib import Path

out = Path("../tmp/x388-docs")
app = Sphinx(
    "docs",
    "docs",
    out / "html",
    out / "doctrees",
    "html",
    confoverrides={"intersphinx_mapping": {}},
    warningiserror=True,
    keep_going=True,
    status=None,
)
app.build()
print("Sphinx status", app.statuscode)
raise SystemExit(app.statuscode)
