"""Equivalent of the warning-fatal site build with external inventories disabled."""
from pathlib import Path
from sphinx.application import Sphinx
docs=Path('docs').resolve()
out=Path('../site').resolve()
app=Sphinx(str(docs),str(docs),str(out/'html'),str(out/'trees'),'html',
           confoverrides={'intersphinx_mapping':{}},warningiserror=True,keep_going=True)
app.build()
raise SystemExit(app.statuscode)
