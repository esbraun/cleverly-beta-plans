import sys, os, runpy
from pathlib import Path
import cleverly
tree, job = sys.argv[1:]
root = Path(tree).resolve()
here = Path(__file__).parent
assert Path(cleverly.__file__).resolve().is_relative_to(root/'src')
print(tree, Path(cleverly.__file__).resolve().relative_to(root).as_posix())
if job=='test':
    import pytest, uuid
    temp=Path('tmp')/uuid.uuid4().hex
    sys.exit(pytest.main(['-q','-p','no:cacheprovider','--tb=short',f'--basetemp={temp}',str(here/'case.py')+'::test_hand_computed']))
runpy.run_path(str(here/(job+'.py')),init_globals={'tree':tree,'here':here})
