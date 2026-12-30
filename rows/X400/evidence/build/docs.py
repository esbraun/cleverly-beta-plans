"""Offline equivalents of the docs-impact, prose and Sphinx checks."""
import sys,runpy
from pathlib import Path
import cleverly
from tests import docs_impact
root=Path.cwd()
assert Path(cleverly.__file__).is_relative_to(root/"src")
original=docs_impact.git
def scoped(*args,**kw):
    if args[0]=="diff":
        args=(*args,"--","src","docs","tests/unit")
    return original(*args,**kw)
docs_impact.git=scoped
sys.argv=["tests.docs_impact","--worktree","--base","HEAD","--body-file",str(Path(__file__).with_name("body.md"))]
try:
    print("impact",docs_impact.main())
except SystemExit as err:
    print("impact",err)
for page in ["user-guide/"+p for p in ("survival-exact-times","mediation","policies")]+["technical-reference/"+p for p in ("adaptive-iptw","blip-projections","continuous-time-longitudinal","continuous-time-survival","mediation","point-treatment-tmle","structural-dynamic-effects")]:
    sys.argv=["tests.prose","--path","docs/"+page+".md"]
    try:
        runpy.run_module("tests.prose",run_name="__main__")
    except SystemExit as err:
        print(page,err)
if "--sphinx" in sys.orig_argv:
    from sphinx.application import Sphinx
    output=root.parent/"tmp"/"site"
    app=Sphinx(str(root/"docs"),str(root/"docs"),str(output/"html"),str(output/"cache"),"html",
               confoverrides={"intersphinx_mapping":{}},warningiserror=True,keep_going=True,status=None)
    app.build()
    print("Sphinx status",app.statuscode)
    sys.exit(app.statuscode)
