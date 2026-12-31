from pathlib import Path
import sys, warnings, cleverly
tree=sys.argv[1]
assert Path(cleverly.__file__).resolve()==Path(tree,'src/cleverly/__init__.py').resolve()
print(tree,'import verified')
warnings.simplefilter('ignore')
import numpy as np, pandas as pd
from cleverly.longitudinal import sequential as seq,LTMLE,SDR
from cleverly.learners.crossfit import Folds
from cleverly._inference_status import LONGITUDINAL_ESTIMAND_FLOORS as floors,UNMEASURED_LONGITUDINAL_ENTRIES as unmeasured
from tests.discrete_law_longitudinal import CellMeans
def law(case):
    rows=[]
    for g in range(40 if case=='40' else 39):
        for a in range(2):
            for j in range(6):
                first=j==0
                last=first or (not a and j==1)
                w=1.
                if case in ('one','empty') and a and not first:
                    w=float(case=='one' and g==0 and j==1)
                    last=not w
                if case in ('39','40','unequal'): w=1.003 if g==0 else 1.
                if case=='edge': w=1.000000002 if j in (2,4) else 1.
                rows.append((g,g%2,a,float(first),float(last),w,j))
    rows.extend((41,i%2,1,0.,1.,0.,i) for i in range(80))
    return pd.DataFrame(rows,columns=['g','W','A','Y1','Y2','wt','j'])
def run(case,d):
    kw=dict(outcome=['Y1','Y2'],treatment='A',baseline=['W'],weights='wt')
    if case in ('39','40'): kw['id']='g'
    if case=='edge':
        d['B']=np.where(d.wt==0,1,(d.j%2)).astype(int)
        d.loc[d.Y1==1,'B']=np.nan
        kw['treatment']=['A','B']
    if case=='compete':
        d['D1']=0.
        d['D2']=((d.j==4)&(d.Y2==0)).astype(float)
        kw['outcome']={'y':['Y1','Y2'],'d':['D1','D2']}
    args=dict(outcome_learner=CellMeans(), treatment_learner=CellMeans())
    if case=='hazard': args['survival_model']='hazard'
    else: args['pseudo_learner']=CellMeans()
    k=5 if case in ('fixed','redraw') else 1
    est=(SDR if case=='sdr' else LTMLE)({'a':1,'b':0},reference='b',horizons=[2],n_folds=k,random_state=31,simultaneous=False,**args)
    if case=='fixed': est._frozen_folds=(Folds((d.g%5).to_numpy(),5),)
    try: r=est.fit(d,**kw)
    except Exception as exc: return (type(exc).__name__,str(exc)[:160]),{},[]
    info,nums,cells={},{},[]
    for key,e in r.estimates.items():
        info[key]=(e.inference,e.support.label,e.supplies_inference,e.node is not None)
        nums[key]=[float(x) for x in (e.psi,e.node.node_variance if e.node else 0,*(e.ci if e.supplies_inference else ()))]
    for name,f in r.fits.items():
        info[name]=seq.constant_nodes(f)
        if case=='sdr': continue
        for c in seq.boundary_cells(f):
            info[name,c.time]=(c.value,int((c.rows & (f.obs_weights>0)).sum()))
            cells.append((name,c.time,c.value,*[None if x is None else np.asarray(x).tobytes() for x in (c.rows,c.order,c.mass)]))
            if c.mass is not None:
                assert not np.any(c.mass[f.obs_weights==0])
                if c.order is not None: assert not np.any(c.order[f.obs_weights==0])
    return info,nums,cells
snap=[sorted(map(str,floors.items())),sorted(map(str,unmeasured))]
print('floors',len(floors),len(unmeasured))
for case in 'plain empty one 39 40 unequal compete hazard fixed redraw sdr edge'.split():
    d=law(case)
    b=run(case,d[d.wt>0].reset_index(drop=True))
    snap.append(b)
    if tree=='main':
        print(case, str(b[0])[:115]); continue
    a=run(case,d)
    if a[0]!=b[0] or not a[1]:
        print(case,'full/delete',a[0],b[0]); continue
    delta=np.max([np.max(np.abs(np.subtract(v,b[1][k]))) for k,v in a[1].items()])
    print(case,'matched decisions',str(list(a[0].values())[0]),'max delta',delta)
    print('max psi/node/ci', [max(abs(x[i]-b[1][key][i]) for key,x in a[1].items() if len(x)>i) for i in range(4)])
Path('scratch',tree+'.txt').write_bytes(repr(snap).encode())



