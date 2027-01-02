from sphinx.application import Sphinx
from pathlib import Path
out=Path("../html")
app=Sphinx("docs","docs",out,out/".doctrees","html",confoverrides={"intersphinx_mapping":{}},warningiserror=True,keep_going=True)
app.build(filenames=[str(p) for p in Path("docs").rglob("*.md") if p.name in {"longitudinal.md","longitudinal-plans.md","longitudinal-estimators.md","longitudinal-tmle.md","few-cluster-longitudinal-designs.md","inference.md"}])
raise SystemExit(app.statuscode)
