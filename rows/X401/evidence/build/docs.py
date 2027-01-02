"""Restrict the worktree diff to the actual edit roots."""
from tests import docs_impact as d
g=d.git
def limited(*args,**kw):
    if args[0] in ('diff','ls-files'):
        args=(*args,'--','src','docs','tests/unit')
    return g(*args,**kw)
d.git=limited
raise SystemExit(d.main(['--base','HEAD','--worktree']))
