"""Build the stored pages with external inventories disabled."""
from sphinx.application import Sphinx
from pathlib import Path
out=Path('../html').resolve()
app=Sphinx('docs','docs',str(out),str(out/'.doctrees'),'html',confoverrides={'intersphinx_mapping':{}},warningiserror=True,parallel=1)
app.build()
raise SystemExit(app.statuscode)
