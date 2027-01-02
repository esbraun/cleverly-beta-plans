from sphinx.application import Sphinx
from pathlib import Path
target=Path("../sphinx")
app=Sphinx("docs","docs",target/"html",target/"doctree","html",confoverrides={"intersphinx_mapping":{}},warningiserror=True)
app.build()
raise SystemExit(app.statuscode)
