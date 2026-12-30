import sys,runpy,os
from pathlib import Path
import cleverly
print(Path(cleverly.__file__).relative_to(Path.cwd()))
assert Path(cleverly.__file__).is_relative_to(Path.cwd()/'src')
sys.argv.pop(0)
if sys.argv[0]=='-m':
    sys.argv.pop(0)
    runpy.run_module(sys.argv[0],run_name='__main__',alter_sys=True)
else:
    sys.path.insert(0,str(Path(sys.argv[0]).parent))
    runpy.run_path(sys.argv[0],run_name='__main__')
