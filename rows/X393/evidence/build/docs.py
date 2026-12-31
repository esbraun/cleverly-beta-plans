"""Run from tmle without network or unscoped diffs."""
import sys
from pathlib import Path
if sys.argv[1]=="impact":
    from tests import docs_impact as impact
    git=impact.git
    def scoped(*args,**kwargs):
        if args[0]=="diff":
            args=(*args,"--","src","docs","tests/unit")
        return git(*args,**kwargs)
    impact.git=scoped
    sys.argv=["docs_impact","--base","HEAD","--worktree",*sys.argv[2:]]
    raise SystemExit(impact.main())
else:
    from sphinx.application import Sphinx
    app=Sphinx("docs","docs","../tmp/html","../tmp/doctrees","html",
        confoverrides={"intersphinx_mapping":{}},warningiserror=True,
        freshenv=True,parallel=1)
    app.build()
    raise SystemExit(app.statuscode)

