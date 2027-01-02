"""Check real output, keeping plots optional where the result has no default plot."""
import re, sys, json, warnings, hashlib
import matplotlib.pyplot as plt
import numpy as np
from tests.unit._capability_sweep_support import KINDS
from cleverly.utils.frames import as_frame
from cleverly.validation.interval_check import interval_check_refusal, interval_check_call

def leak(value):
    body=str(value).replace('low_support','window_count')
    return re.findall(r'.{0,24}\b(?:supported|experimental)\b.{0,45}|\b\w*support(?:_reason|_limits|_evidence)?[\x27"]\s*:',body,re.I)

def inspect(k,surface,value):
    if bad:=leak(value):
        print('READ',k,surface,bad)
    # Plant on a copy of each inspected surface. A genuine theory gap must
    # never mask the inserted key, even in a deeply nested result.
    for prefix in ("","band_","bootstrap_","simultaneous_","pooled_","fold_evaluated_"):
        key=prefix+"support_reason"
        planted=[{"inner":{key:"x"}},value]
        assert key in str(leak(str(planted)[:80]))
        assert planted.pop() is value
    assert leak(' supported')
    assert leak(' experimental')

def clean(text):
    return re.sub(r'\s+','',str(text))

def audit(k,kind,index):
    try:
        r=kind.fit()
    except Exception as exc:
        inspect(k,'refusal',exc)
        print('REFUSAL',k,type(exc).__name__,str(exc)[:50])
        return
    inspect(k,'repr',repr(r))
    summary=str(r.summary())
    inspect(k,'summary',summary)
    from cleverly import _cautions as ca
    for code in ca.CODES:
        if code!="experimental" and code in summary:print('RAW',k,code)
    for line in ca.lines(getattr(r,'estimates',{}) or {}):
        if line.startswith("Assumptions:"):continue
        if clean(line) not in clean(summary):print("LINE",k,line[:130])

    inspect(k,'full',str(r.summary(detail='full')))
    frame=as_frame(r.to_frame()).to_dict(as_series=False)
    inspect(k,'frame',frame)
    if hasattr(r,'to_dict'):
        inspect(k,'dict',r.to_dict())
    if hasattr(r,'plot'):
        try:
            options={'competing':dict(cause='death'),'separable':dict(cause='death'),'curve_projection_repeated':dict(modifier='W1',at={'W2':0.0})}
            fig=r.plot(**options.get(k,{}))
            from cleverly.plotting import notes
            inspect(k,'plot notes',notes(fig))
            inspect(k,'plot',[t.get_text() for t in fig.findobj() if hasattr(t,'get_text')])
        except Exception as e:
            print('PLOT',k,type(e).__name__,str(e)[:75])
            inspect(k,'plot refusal',e)
        finally:
            plt.close('all')
    if hasattr(r,"assess") :
        try:
            import inspect as signature_api
            options={k:v for k,v in dict(include_redraws=False,random_state=910045+index).items() if k in signature_api.signature(r.assess).parameters}
            report=r.assess(**options)
            inspect(k,'assessment',[item.detail for group in (report.validation,report.diagnostics,report.sensitivity) for item in group.items])
            print('VERDICT',k,[(x.name,str(x.status)) for group in (report.validation,report.diagnostics,report.sensitivity) for x in group.items])
        except Exception as exc:
            print('ASSESS',k,type(exc).__name__,str(exc)[:80])
    for name,e in (getattr(r,'estimates',None) or {}).items():
        if not e.supplies_inference:continue
        d=e.to_dict()
        inspect(k,'item',d)
        inspect(k,'item repr',repr(e))
        raw=np.asarray([e.psi,e.std_error,*e.ci,e._reported_pvalue()],dtype='float64').tobytes()
        print('BITS',k,name,hashlib.sha256(raw).hexdigest())
        if 'cautions' not in d:continue
        records=d['caution_counts']
        assert set(d['cautions'])=={c.code for c in e.cautions}
        assert len(records)==len(e.cautions)
        cells=[json.loads(cell) if isinstance(cell,str) else cell for cell in frame.get('caution_counts',[])]
        if records not in cells:print('FRAME',k,name, list(frame)[:5])
        if "estimand" in frame and name in frame["estimand"]:
            row=frame["estimand"].index(name)
            assert cells[row]==records
            assert frame['cautions'][row]==', '.join(d['cautions'])
            assert json.loads(frame["assumptions"][row])==d["assumptions"]
        for c,record in zip(e.cautions,records,strict=True):
            assert (c.code,c.count,c.line)==(record['code'],record['count'],record['line'])
            assert set(record)=={"where","code","count","line","share"}
            if clean(c.advice()) not in clean(summary):print("MISS",k,name,c.code,c.advice())
        for a in d['assumptions']:
            if clean(a) not in clean(summary):
                from cleverly._support import CLUSTER_POPULATION
                if a==CLUSTER_POPULATION and 'Thisisnotasafelimit.' in clean(summary):
                    print('COUNTED',k,name)
                else: print('ASSUMPTION',k,name,a)
        if 'result.check_interval(' in summary and hasattr(r,'check_interval'):
            call=interval_check_call(r,name)
            if clean(call) in clean(summary):
                assert interval_check_refusal(r,name) is None
                print('CALL',k,call)
for index,(k,kind) in enumerate(KINDS.items()):
    if index%int(sys.argv[2])!=int(sys.argv[1]):continue
    if len(sys.argv)>3 and index not in {84,103,107,109,114,115,165}:continue
    print('RUN',index,k,flush=True)
    with warnings.catch_warnings(record=True) as ws:
        warnings.simplefilter('always')
        try:audit(k,kind,index)
        except Exception as e:print('ERROR',k,type(e).__name__,str(e)[:100])
        for w in ws:inspect(k,'warning',w.message)
