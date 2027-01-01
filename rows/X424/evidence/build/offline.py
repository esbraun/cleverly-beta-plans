from sphinx.application import Sphinx
import sys
app=Sphinx('docs','docs','../html','../doctrees','html',confoverrides={'intersphinx_mapping':{}},warningiserror=True)
app.build()
sys.exit(app.statuscode)
