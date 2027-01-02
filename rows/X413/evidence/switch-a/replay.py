"""Compare each nineteenth capability, using independent processes and no study draws."""
import hashlib,inspect,json,sys,warnings
import numpy as np
import cleverly
from tests.unit._capability_sweep_support import KINDS

def bits(value):
    return hashlib.sha256(np.asarray(value,dtype='<f8').tobytes()).hexdigest()

def compare(a,b):
    assert set(a)==set(b)
    return [k for k in a if a[k]!=b[k]]

def check():
    a,b=[json.load(open(p)) for p in sys.argv[2:]]
    print("raw differences",compare(a,b))
    old=" The BCa interval is experimental until a registered study measures it."
    for k in a:
        if k.startswith("warning "):
            a[k]=[[category,text.removesuffix(old) if category=="SparseInfluenceWarning" else text] for category,text in a[k]]
    print('keys',len(a),'changed after removing the retired BCa sentence',compare(a,b))
    assert not compare(a,b)
    for key in ['variance','refusal','warning','licence','verdict']:
        field=next(k for k in a if k.startswith(key+' ') and a[k])
        altered=dict(b)
        if key=='variance':
            value=float.fromhex(b[field])
            altered[field]=float(np.nextafter(value,np.inf)).hex()
        else: altered[field]=None
        assert compare(a,altered)==[field]
        print(key,'detected and removed',field)
        assert not compare(a,b)

def run():
    out={}
    for i,(key,kind) in enumerate(KINDS.items()):
        if i%19:continue
        with warnings.catch_warnings(record=True) as ws:
            warnings.simplefilter('always')
            try:r=kind.fit()
            except Exception as exc:
                out['refusal '+key]=[type(exc).__name__,str(exc)]
                continue
            if hasattr(r,'assess'):
                opts={k:v for k,v in dict(include_redraws=False,random_state=910045+i).items() if k in inspect.signature(r.assess).parameters}
                report=r.assess(**opts)
                for group in ('validation','diagnostics','sensitivity'):
                    for row in getattr(report,group).items:
                        tag=f'{key} {group} {row.name}'
                        out['verdict '+tag]=str(row.status)
                        out['refusal '+tag]=str(getattr(getattr(row,'refusal',None),'reason',None)) if 'unavailable' in str(row.status) else ''
            for n,e in (getattr(r,'estimates',None) or {}).items():
                tag=key+' '+n
                out['status '+tag]=e.inference
                out['licence '+tag]=repr(e.support)
                out['variance '+tag]=float(e.variance).hex()
                out['curve '+tag]=bits(e.influence_curve)
                if e.supplies_inference:
                    out['interval '+tag]=bits([e.psi,e.std_error,*e.ci,e._reported_pvalue()])
                if e.bootstrap is not None:
                    out['bootstrap '+tag]=bits(e.bootstrap.draws)
            out['warning '+key]=[(w.category.__name__,str(w.message)) for w in ws if w.category.__name__!='OutcomeTailWarning']
    print(json.dumps(out,sort_keys=True,indent=1))
if sys.argv[1]=='check':check()
else:
    assert ('/'+sys.argv[1]+'/src/cleverly/') in cleverly.__file__
    run()
