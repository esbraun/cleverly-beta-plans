import sys
from pathlib import Path

from sphinx.application import Sphinx

out = Path(sys.argv[1])
app = Sphinx(
    "docs",
    "docs",
    out / "html",
    out / "cache",
    "html",
    confoverrides={"intersphinx_mapping": {}},
    warningiserror=True,
)
app.build()
raise SystemExit(app.statuscode)
