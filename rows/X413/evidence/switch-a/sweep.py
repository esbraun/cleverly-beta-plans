import json,re,warnings,traceback,sys,hashlib
from tests.unit._capability_sweep_support import KINDS
from cleverly.utils.frames import as_frame
from cleverly import _cautions as ca
def leak(s):
    return re.findall(r'.{0,32}\bsupported\b.{0,35}|.{0,30}\bexperimental\b.{0,40}|[\w]*support(?:_reason|_limits|_evidence)?[\'"]:',s,re.I)[:4]
def run(k,kind):
    try:r=kind.fit()
    except Exception as e:
        print(k,'FIT',str(e)[:150]);return
    for what,get in [('repr',lambda:repr(r)),('summary',lambda:str(r.summary())),('full',lambda:str(r.summary(detail="full"))),('frame',lambda:as_frame(r.to_frame()).to_dict(as_series=False))]:
        try:
            v=get()
            if what=='summary': summary=v
            if what=='frame': frame=v
            if bad:=leak(str(v)): print(k,what,bad)
        except Exception as e:
            t=traceback.extract_tb(e.__traceback__)[-1]
            print(k,'ERROR',what,t.filename.split('/')[-1],t.lineno,str(e)[:120])
    for n,e in (getattr(r,'estimates',None) or {}).items():
        if not e.supplies_inference:continue
        d=e.to_dict()
        print('NUM',k,n,hashlib.sha256(repr((e.psi,e.std_error,e.ci,e.support,e.inference,e._reported_pvalue(),e.bootstrap and e.bootstrap.ci)).encode()).hexdigest())
        if 'cautions' not in d:continue
        for c in e.cautions:
            if 'summary' in locals() and (c.code not in summary or (c.count is not None and c.level_outcome is None and f'{c.count:.4g}' not in summary)):print(k,'MISSING',n,c.code,c.count)
            if 'frame' in locals() and c.code not in str(frame.get('cautions')): print(k,'FRAME',n,c.code)
for i,(k,kind) in enumerate(KINDS.items()):
    if i%int(sys.argv[2])!=int(sys.argv[1]):continue
    print('RUN',i,k,flush=True)
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter('always')
        try:run(k,kind)
        except Exception as e:print(k,'ERROR',type(e).__name__,str(e)[:100])
        for item in w:
            if bad:=leak(str(item.message)):print(k,'warning',bad)
