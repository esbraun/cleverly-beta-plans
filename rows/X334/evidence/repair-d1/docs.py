"""Build the documentation locally with remote inventories disabled."""

from pathlib import Path
import cleverly
from sphinx.application import Sphinx

print(cleverly.__file__)
out = Path("../tmp/docs-d1").resolve()
app = Sphinx(
    "docs",
    "docs",
    str(out / "html"),
    str(out / "trees"),
    "html",
    confoverrides={"intersphinx_mapping": {}},
    warningiserror=True,
    keep_going=True,
)
app.build()
raise SystemExit(app.statuscode)
