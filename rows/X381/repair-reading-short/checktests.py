from common import *
import itertools
for name,fn in list(globals().items()):
 if name.startswith('test_') and 970<=fn.__code__.co_firstlineno<1115:
    cases=[{}]
    for mark in getattr(fn,'pytestmark',[]):
        names=[x.strip() for x in mark.args[0].split(',')]
        cases=[k|dict(zip(names,(a,) if len(names)==1 else a)) for a in mark.args[1] for k in cases]
    for k in cases:
        print(fn.__code__.co_firstlineno,k,end=' ')
        with pytest.MonkeyPatch.context() as m:
            if 'monkeypatch' in inspect.signature(fn).parameters:k['monkeypatch']=m
            try:fn(**k);print('PASS')
            except BaseException as e: print('FAIL',type(e).__name__,str(e)[:56],inspect.trace()[-1].lineno)

