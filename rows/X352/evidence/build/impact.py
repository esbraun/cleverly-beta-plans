from pathlib import Path
from tests import docs_impact as d
git = d.git
def scoped(*args, **kw):
    if args[0]=='diff' and '--' not in args:
        args += ('--','src','docs','tests/unit','tests/studies','tests/tiers.py','tests/docs_map.py','tests/canonical/recorded-before.md')
    return git(*args,**kw)
d.git=scoped
raise SystemExit(d.main(['--base','HEAD','--worktree','--body-file',str(Path(__file__).with_name('waivers.txt'))]))

