"""Equivalent of the installed nox docs build, with external inventories disabled."""
from pathlib import Path
import cleverly
from sphinx.application import Sphinx
import sys
assert Path(cleverly.__file__).resolve()==Path.cwd()/"src/cleverly/__init__.py"
print(Path.cwd().name,"src/cleverly/__init__.py")
out=Path("../tmp")/sys.argv[1]
app=Sphinx("docs","docs",str(out/"html"),str(out/"doctrees"),"html",confoverrides={"intersphinx_mapping":{}},warningiserror=True,parallel=1)
app.build()
sys.exit(app.statuscode)
