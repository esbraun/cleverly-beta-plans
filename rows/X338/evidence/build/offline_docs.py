"""The Sphinx production builder with external inventory fetching disabled."""

from pathlib import Path
import cleverly
from sphinx.application import Sphinx

root = Path.cwd()
assert Path(cleverly.__file__).resolve().is_relative_to(root / "src")
out = root.parent / "tmp" / "docs338"
app = Sphinx(
    root / "docs",
    root / "docs",
    out / "html",
    out / "doctrees",
    "html",
    confoverrides={"intersphinx_mapping": {}},
    warningiserror=True,
    keep_going=True,
    parallel=1,
)
app.build()
raise SystemExit(app.statuscode)
