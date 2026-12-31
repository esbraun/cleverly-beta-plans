"""Build with the installed docs tools and external inventories disabled."""

from pathlib import Path
import sys, cleverly
from sphinx.application import Sphinx

assert Path(cleverly.__file__).resolve() == Path.cwd() / "src/cleverly/__init__.py"
print("tmle/src/cleverly/__init__.py")
tmp = Path.cwd().parent / "tmp/sphinx"
app = Sphinx(
    "docs",
    "docs",
    str(tmp / "html"),
    str(tmp / "doctrees"),
    "html",
    confoverrides={"intersphinx_mapping": {}},
    warningiserror=True,
)
app.build()
sys.exit(app.statuscode)
