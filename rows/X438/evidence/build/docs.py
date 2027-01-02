from sphinx.application import Sphinx
import sys
app=Sphinx('docs','docs',sys.argv[1]+'/html',sys.argv[1]+'/doctrees','html',confoverrides={'intersphinx_mapping':{}},warningiserror=True,keep_going=True)
app.build()
sys.exit(app.statuscode)
