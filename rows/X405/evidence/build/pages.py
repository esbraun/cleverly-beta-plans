"""Run the strict site build with remote inventories disabled."""
from sphinx.application import Sphinx
app=Sphinx("docs","docs","../html","../doctrees","html",confoverrides={"intersphinx_mapping":{}},warningiserror=True)
app.build(filenames=["docs/development/testing-strategy.md","docs/development/pull-requests.md","docs/technical-reference/point-treatment-tmle.md"])
raise SystemExit(app.statuscode)
