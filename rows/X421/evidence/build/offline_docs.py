"""Build with the locked environment and without remote inventories."""
from sphinx.application import Sphinx
import sys
app=Sphinx('docs','docs',sys.argv[1],sys.argv[2],'html',confoverrides={'intersphinx_mapping':{}},warningiserror=True,keep_going=True)
app.build()
raise SystemExit(app.statuscode)
