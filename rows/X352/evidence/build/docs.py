from sphinx.application import Sphinx
from pathlib import Path
import cleverly
assert Path(cleverly.__file__).is_relative_to(Path.cwd()/'src')
app = Sphinx('docs','docs','../tmp/html','../tmp/doctrees','html',confoverrides={'intersphinx_mapping':{}},warningiserror=True)
app.build()
print('status',app.statuscode)
raise SystemExit(app.statuscode)

