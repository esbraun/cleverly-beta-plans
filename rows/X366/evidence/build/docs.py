"""Offline docs checks. Scope the impact tool's git calls to the edited areas."""
from pathlib import Path
import sys,runpy
from tests import docs_impact
import cleverly
assert Path(cleverly.__file__).is_relative_to(Path.cwd()/'src')
original=docs_impact.git
def scoped(*args,**kw):
    if args[0]=='diff':args=(*args,'--','src','docs','tests/unit')
    return original(*args,**kw)
docs_impact.git=scoped
print('impact',docs_impact.main(['--base','HEAD','--worktree','--body-file',str(Path(__file__).with_name('waivers.md'))]))
for name in ('collaborative-tmle','cv-tmle','inference','msm-projections','scope-and-refusals'):
    sys.argv=['tests.prose','--path',f'docs/technical-reference/{name}.md']
    try:runpy.run_module('tests.prose',run_name='__main__')
    except SystemExit as e:print(name,e.code)
if not __import__('importlib.util').util.find_spec('myst_nb'): sys.exit('Offline docs unavailable: myst_nb missing')
from sphinx.application import Sphinx
app=Sphinx('docs','docs','../tmp/html','../tmp/doctrees','html',
           confoverrides={'intersphinx_mapping':{}},warningiserror=True,keep_going=True,status=None)
app.build()
print('Sphinx status',app.statuscode)
