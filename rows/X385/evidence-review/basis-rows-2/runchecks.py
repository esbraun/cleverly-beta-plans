from base import *
import runpy,sys,pytest
for name in ('fitcheck','memory','probe','triangle','limits'):
    try:runpy.run_path('scratch/'+name+'.py')
    except SystemExit:pass
    except Exception:
        import traceback
        traceback.print_exc()
for rev in ('55b7fe9e','91437cd3','head'):
    mod=new
    if rev!='head':
        mod=types.ModuleType('other')
        exec(subprocess.check_output(['git','-C','tmle','show',rev+':src/cleverly/_model_scope.py']),vars(mod))
    cleverly._model_scope=sys.modules[new.__name__]=mod
    print(rev,pytest.main(['-q','-p','no:cacheprovider','--basetemp=tmp/review'+rev,'tmle/tests/unit/test_constant_level.py','--tb=short','--disable-warnings']+([] if rev=='head' else ['-k','test_weak_link_order'])))
