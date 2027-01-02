from tests.unit._capability_sweep_support import KINDS
from cleverly.validation.interval_check import interval_check_refusal, interval_check_call
import sys, warnings
for i,(key,kind) in enumerate(KINDS.items()):
    if i%int(sys.argv[2])!=int(sys.argv[1]):continue
    if key not in {line.split()[1] for line in open(sys.argv[3]) if line.startswith("CALL ")}:continue
    with warnings.catch_warnings():
        warnings.simplefilter('ignore')
        try:r=kind.fit()
        except Exception:continue
        body=''.join(str(r.summary()).split())
        if 'result.check_interval(' not in body:continue
        for name in r.estimates:
            text=interval_check_call(r,name)
            if ''.join(text.split()) not in body:continue
            assert interval_check_refusal(r,name) is None
            args=() if len(r.estimates)==1 else (name,)
            try:
                response=r.check_interval(*args,n_draws=1,random_state=936521+i,n_jobs=1)
                print(key,text,type(response).__name__)
            except Exception as exc:print('ERROR',key,text,type(exc).__name__,str(exc)[:100])
