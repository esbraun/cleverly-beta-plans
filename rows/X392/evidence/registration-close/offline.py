"""Build from the library root using the installed docs environment, without inventories."""

import sys
from pathlib import Path
from sphinx.application import Sphinx

target = Path(sys.argv[1]).resolve()
app = Sphinx(
    Path("docs").resolve(),
    Path("docs").resolve(),
    target / "html",
    target / "doctrees",
    "html",
    confoverrides={"intersphinx_mapping": {}},
    warningiserror=True,
    keep_going=True,
)
app.build()
sys.exit(app.statuscode)
