"""Run docs impact with a path on both diff calls and prepare an offline Sphinx config."""
import sys,runpy
from pathlib import Path
from tests import docs_impact as impact
orig=impact.git
def restricted(*args,**kw):
 if args[0]=='diff' and '--' not in args:
  args=(*args,'--','src','tests/unit','docs','tests/canonical/recorded-before.md')
 return orig(*args,**kw)
impact.git=restricted
cfg=Path('../scratch/offline')
cfg.mkdir(exist_ok=True)
(cfg/'conf.py').write_text("""from pathlib import Path
__file__=str(Path('../../tmle/docs/conf.py').resolve())
exec(compile(Path(__file__).read_text(encoding='utf8'), __file__, 'exec'))
intersphinx_mapping={}
templates_path=[str(ROOT/'docs/_templates')]
html_static_path=[str(ROOT/'docs/_static')]
""",newline='\n')
for path in ('conditional-effects','method-evidence/score-assessment'):
 sys.argv=['tests.prose','--path',f'docs/technical-reference/{path}.md']
 try:runpy.run_module('tests.prose',run_name='__main__')
 except SystemExit as e:print('prose',path,e.code)
raise SystemExit(impact.main(['--worktree','--base','HEAD',"--body-file",str(Path(__file__).with_name("waivers.md"))]))
