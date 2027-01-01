"""Run in the library checkout with an output directory supplied on the command line."""
import sys
from pathlib import Path

from sphinx.application import Sphinx

output = Path(sys.argv[1]).resolve()
app = Sphinx(
    "docs",
    "docs",
    str(output / "html"),
    str(output / "trees"),
    "html",
    confoverrides={"intersphinx_mapping": {}, "nb_execution_mode": "off"},
    warningiserror=True,
    parallel=1,
)
app.build()
sys.exit(app.statuscode)
