"""Run the documentation builder without fetching inventories or installing the project."""
from sphinx.application import Sphinx
app = Sphinx("docs","docs","docs/_build/html","docs/_build/doctrees","html",
             confoverrides={"intersphinx_mapping":{}},warningiserror=True,keep_going=True)
assert not app.config.intersphinx_mapping
app.build()
raise SystemExit(app.statuscode)
