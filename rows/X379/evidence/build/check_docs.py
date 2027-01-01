"""Render the affected API pages on BASE with external inventories off."""
from pathlib import Path
import sys,shutil
from sphinx.application import Sphinx
def offline(event,args):
    if event in ("socket.connect","socket.getaddrinfo"): raise OSError("offline")
sys.addaudithook(offline)
root=Path("api-check").resolve()
root.mkdir(exist_ok=True)
for sub in ("_static","_templates"):
    shutil.copytree(Path("base/docs")/sub,root/sub,dirs_exist_ok=True)
files=sorted(Path("tmle/docs/api/generated").glob("cleverly.learners.Parametric*.rst"))
for f in files:
    # BASE predates this attribute.
    (root/f.name).write_text(f.read_text().replace(".. autoattribute:: ParametricFitDiagnostics.retry",""))
(root/"index.rst").write_text("Check\n=====\n\n.. toctree::\n\n"+"".join("   "+f.stem+"\n" for f in files))
app=Sphinx(str(root),"base/docs","base-html","base-doctrees","html",
    confoverrides={"intersphinx_mapping":{},"root_doc":"index"},warningiserror=True)
app.build()
raise SystemExit(app.statuscode)
