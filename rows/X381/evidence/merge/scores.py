"""Same external scores on both builds, plus a search for a naturally active guard."""
import warnings,hashlib,sys,json
from pathlib import Path
import numpy as np
from tests.unit.test_score_silent_cells import ec,frame,pattern,assess,_jk1,ReplicateDesign,pd
from cleverly.inference import _projection_leverage as L
warnings.simplefilter('ignore')
setup=Path(__file__).resolve().parents[2]/'probes/third/routes3.py'
exec(setup.read_text().split('for name, (data, kw)')[0].replace('n_folds=3','n_folds=10'))
calls=[]
if hasattr(L,'_guard_fraction'):
    fraction=L._guard_fraction
    def spy(b,f,t):
        a=fraction(b,f,t)
        calls.append(a)
        if a<1:
            print('guard',a,'limit eigenvalue',np.linalg.eigvalsh(a*(b-L._BENCHMARK*f)-t)[-1])
        return a
    L._guard_fraction=spy
def report(label,a):
    nums=[];h=hashlib.sha256()
    def pack(x):
        if isinstance(x,np.ndarray):
            h.update(x.tobytes())
        else:h.update(repr(x).encode())
    pack((a.status,a.span))
    for part in [a,a.compared]:
        if part is None:continue
        for name,e in part.estimates.items():
            v=(part.column,name,e.psi,e.plugin_std_error,e.score_offset,e.reference_df,e.inference,e.support.label)
            nums.append(v)
            pack(v);pack(e.influence_curve)
            for c in e.deciding:pack(c.coefficients);pack(c.row_count)
    print('fit',label,h.hexdigest(),json.dumps(nums),flush=True)
if 'search' not in sys.argv:
    for case in ('iid','pair','weights','cluster','jackknife','missing'):
        data,kw=CASES[case]
        for scale in ('difference','log_ratio'):
            (fit,rows,sc),k=capture(data,scale,**kw)
            s=.15+.25*data.W.to_numpy()
            for tag,values in [('one',{'S':s}),('two',{'S':s,'Z':.08+.22*data.W.to_numpy()**2}),('offset',{'S':s,'Z':s+.1}),('small',{'S':1e-12*s,'Z':-1e-12*s})]:
                report('-'.join((case,scale,tag)),shipped(fit,rows,values,**k))
    exec((setup.parents[2]/'evidence/build/zero.py').read_text())
else:
    for seed in range(80):
        d=frame(pattern(240,0.,1.),binary=False,seed=seed)
        (fit,rows,_),k=capture(d,'difference',cluster='psu')
        for strength in (10,100,1000,1e4):
            s=d.W.to_numpy().copy()
            s[d.psu==3]+=strength
            try:a=shipped(fit,rows,{'S':s,'Z':d.W.to_numpy()**2},**k)
            except Exception:continue
            if calls and calls[-1]<1:
                report(f'{seed}-{strength}',a);break
        else:continue
        break
print('calls',len(calls),'active',sum(a<1 for a in calls))
