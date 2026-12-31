"""Equivalent to docs -W, with external inventory downloads disabled."""
from pathlib import Path
import cleverly
from sphinx.application import Sphinx
assert Path(cleverly.__file__).resolve().is_relative_to(Path.cwd()/"src")
print("tmle/src/cleverly/__init__.py")
app=Sphinx("docs","docs","../tmp/html","../tmp/doctrees","html",
           confoverrides={"intersphinx_mapping":{}},warningiserror=True,keep_going=True)
app.build()
raise SystemExit(app.statuscode)
