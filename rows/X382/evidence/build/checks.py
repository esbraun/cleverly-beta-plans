"""Run from the selected worktree, with its src and root first on PYTHONPATH."""
from pathlib import Path
import os,sys,cleverly,pytest
from tests.tiers import tier_of
home=Path.cwd()
assert Path(cleverly.__file__).resolve().is_relative_to(home/'src')
print('checked import',home.name+'/src/cleverly/__init__.py',flush=True)
evidence=Path(__file__).resolve().parent
name=sys.argv[1]
scratch=home.parent/'tmp'
if name=='static':
    os.environ['CLEVERLY_TEST_TIER']='static'
    files=['tests/unit','--ignore=tests/unit/test_method_evidence.py']
elif name=='near':
    files=[p for p in (evidence/'selected.txt').read_text().splitlines() if tier_of(Path(p))!='static']
    print('additional files',len(files),flush=True)
else:
    files=sys.argv[2:]
workers=['-n','2','--dist','loadgroup'] if name in ['static','near'] else []
sys.exit(pytest.main(['-q','--disable-warnings','--tb=short','-o','cache_dir='+str(scratch/(home.name+'-cache')),'--basetemp='+str(scratch/(home.name+'-'+name)),*workers,*files]))
