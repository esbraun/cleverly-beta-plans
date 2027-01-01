"""Run the strict site build with remote inventories disabled."""
from sphinx.application import Sphinx
app=Sphinx("docs","docs","../html","../doctrees","html",confoverrides={"intersphinx_mapping":{}},warningiserror=True)
app.build()
raise SystemExit(app.statuscode)
