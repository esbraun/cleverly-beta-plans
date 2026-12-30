"""Run from the selected worktree with src and the tree first on PYTHONPATH."""
from pathlib import Path
import os, sys, runpy, warnings, shutil
import cleverly
here=Path.cwd()
assert Path(cleverly.__file__).is_relative_to(here/'src')
print(here.name, Path(cleverly.__file__).relative_to(here))
out=Path(__file__).resolve().parent
row=out.parents[1]
review=row/'evidence-review'
repeat=review/'repeat'
scratch=here.parent/'scratch'
shutil.copyfile(repeat/'proj.py',scratch/'proj.py')
for script in ('null_control','null_control2','rule','allfail','later','reuse','change','cause','paired','sim','missing','variance'):
    if len(sys.argv)>1 and script not in sys.argv[1:]: continue
    path=next(p/(script+'.py') for p in (row/'probes',review,repeat) if (p/(script+'.py')).exists())
    args=[here.name]
    if script.startswith('null'):
        args=[str(out/(here.name+'-'+script+'.json'))]+(['0','12'] if script.endswith('2') else [])
    if script in ('paired','sim'):
        os.chdir(here.parent)
    if script=='sim':
        # The review runs all 380 only with this argument. cleverly is already loaded.
        args=['trial']
    print(script,flush=True)
    before=sys.argv,sys.path
    sys.argv=[str(path),*args]
    sys.path=[str(path.parent),*sys.path]
    for name in ('base','common','routes','oracle'): sys.modules.pop(name,None)
    with warnings.catch_warnings():
        try: runpy.run_path(str(path),run_name='__main__')
        except ZeroDivisionError as e:
            if script!='variance' or here.name!='base': raise
            print(type(e).__name__,e)
    sys.argv,sys.path=before
    os.chdir(here)
    assert Path(cleverly.__file__).is_relative_to(here/'src')
