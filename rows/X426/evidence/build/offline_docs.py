"""Build from the library root using only locked packages and offline inventories."""
import sys
from sphinx.application import Sphinx
app=Sphinx("docs","docs",sys.argv[1],sys.argv[2],"html",confoverrides={"intersphinx_mapping":{}},warningiserror=True,keep_going=True)
app.build()
raise SystemExit(app.statuscode)
