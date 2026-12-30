"""Limit worktree diffs to edited source, docs and unit tests in the lean checkout."""
from tests import docs_impact as impact
from pathlib import Path
import cleverly,sys
assert Path(cleverly.__file__).resolve().is_relative_to(Path.cwd()/'src')
original=impact.git
def scoped(*args,**kw):
    if args[0]=='diff':
        args=(*args,'--','src','docs','tests/unit')
    return original(*args,**kw)
impact.git=scoped
sys.exit(impact.main(['--base','HEAD','--worktree',*sys.argv[1:]]))
