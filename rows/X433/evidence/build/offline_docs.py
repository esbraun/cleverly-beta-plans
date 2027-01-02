"""Use the locked Sphinx with external inventories disabled."""
from sphinx.application import Sphinx
from pathlib import Path
import sys
out=Path(sys.argv[1])
app=Sphinx("docs","docs",out/"html",out/"doctrees","html",confoverrides={"intersphinx_mapping":{}},warningiserror=True)
app.build()
raise SystemExit(app.statuscode)
