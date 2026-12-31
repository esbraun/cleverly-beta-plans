"""Same warnings gate as the docs nox session, using installed dependencies only."""

from pathlib import Path
import cleverly
from sphinx.application import Sphinx

assert Path(cleverly.__file__).resolve().is_relative_to(Path("src").resolve())
app = Sphinx(
    "docs",
    "docs",
    "../tmp/site",
    "../tmp/doctrees",
    "html",
    confoverrides={"intersphinx_mapping": {}},
    warningiserror=True,
    freshenv=True,
)
app.build()
raise SystemExit(app.statuscode)
