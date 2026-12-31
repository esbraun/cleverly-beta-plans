import sys,runpy,inspect
from pathlib import Path
import cleverly
tree=sys.argv[1]
assert Path(cleverly.__file__).resolve().is_relative_to(Path(tree,'src').resolve())
print(tree,Path(cleverly.__file__).resolve().relative_to(Path(tree).resolve()))
globals().update({k:v for k,v in runpy.run_path('tmle/tests/unit/test_score_silent_cells.py').items() if not k.startswith('__')})
key=RISK+'[S - Z]'

