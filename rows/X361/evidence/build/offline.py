"""Use the installed Sphinx with empty remote inventories and output outside the worktree."""
from sphinx.application import Sphinx
from pathlib import Path
p=Path.cwd().parent/'tmp'
app=Sphinx('docs','docs',str(p/'html'),str(p/'doctrees'),'html',confoverrides={'intersphinx_mapping':{}},warningiserror=True,keep_going=True,parallel=1)
app.build()
raise SystemExit(app.statuscode)
