"""Build with locked dependencies and no remote intersphinx inventories."""
from sphinx.application import Sphinx
from pathlib import Path
import sys
out=Path(sys.argv[1])
app=Sphinx("docs","docs",str(out/"html"),str(out/"doctrees"),sys.argv[2] if len(sys.argv)>2 else "html",
    confoverrides={"intersphinx_mapping":{}},warningiserror=True,keep_going=True,
    status=None)
app.build()
print("Sphinx status",app.statuscode)
raise SystemExit(app.statuscode)
