"""Use the incoming parent as the baseline of the pending merge. Bound both Git diffs."""
from tests import docs_impact as impact
import runpy,sys
from pathlib import Path
git=impact.git
def limited(*args,**kw):
    if args[0]=='merge-base':
        assert args[1:] == ('origin/main','HEAD')
        parent=git('rev-parse','MERGE_HEAD',**kw)
        assert parent.strip()==git('rev-parse','origin/main',**kw).strip()
        return parent
    if args[0]=='diff':
        args=(*args,'--','src','docs','tests/unit','tests/canonical/recorded-before.md')
    return git(*args,**kw)
impact.git=limited
for page in ['conditional-effects','method-evidence/score-assessment']:
    sys.argv=['tests.prose','--path','docs/technical-reference/'+page+'.md']
    try:runpy.run_module('tests.prose',run_name='__main__')
    except SystemExit as e:print('prose',page,e.code)
sys.exit(impact.main(['--worktree','--body-file',str(Path(__file__).with_name('waivers.md'))]))
