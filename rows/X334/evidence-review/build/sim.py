import sys,warnings,os,time; sys.path.insert(0,'/path/to/cleverly-tmle'); warnings.filterwarnings('ignore')
import dataclasses,numpy as np,pandas as pd
import tests.studies.correlated_contrast_interval as M
from cleverly.inference import _hidden as H, skew_widened_ci
M.STUDY=dataclasses.replace(M.STUDY,seed=88812345)
last={}
for nm in('_point','_longitudinal'):
    def mk(f):
        def g(*a):
            r=f(*a); last['e']=r; return r
        return g
    setattr(M,nm,mk(getattr(M,nm)))
R0,C0=H._reach,H._cuts
def no3(w,m,y,p,a): return R0(w,m,y,a)
def no2(w,m,y,p,a): return 0. if np.array_equal(w,m) else C0(w,m,y,p,a)
def whole(o,m,y,a,value=None): return R0(np.ones_like(o),m,y,a,value)
def noempty(o,m,y,a,value=None):
    return R0(o,m,y,a,value) if np.isfinite(y).any() else 0.
def mut(e,**k):
    for n,f in k.items(): setattr(H,n,f)
    try:v=H.hidden_variance(e.components[0]._record,e.components[1]._record,e.alpha)
    finally:H._reach,H._cuts=R0,C0
    return v
def one(cell,rep):
    last.clear(); t=time.time()
    try: row=M.draw(cell,rep)
    except Exception as x: return dict(cell=cell,rep=rep,lost=True,covered=False,error=repr(x)[:150],sec=time.time()-t)
    e,truth=last['e']
    row.update(cell=cell,rep=rep,sec=time.time()-t,status=str(e.inference),scale=e.interval_scale if not row['lost'] else '',label=e.support.label,name=e.name)
    if not row['lost'] and (cell in M.FLOOR_ONLY or cell=='two_ways') and e.interval_scale=='skew_t':
        for n,k in dict(no3=dict(_cuts=no3),no2=dict(_cuts=no2),whole=dict(_reach=whole),noempty=dict(_reach=noempty),big=dict(_reach=lambda *a,**k:1.25*R0(*a,**k)),big15=dict(_reach=lambda *a,**k:1.5*R0(*a,**k)),big2=dict(_reach=lambda *a,**k:2*R0(*a,**k))).items():
            v=mut(e,**k); lo,hi=skew_widened_ci(e.psi,np.sqrt(e.variance+v),e.alpha,df=e.effective_df,acceleration=e.acceleration)
            row[n+'_covered']=lo<=truth<=hi; row[n+'_length']=hi-lo
    return row
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    cells=sys.argv[1].split(','); a,b=int(sys.argv[2]),int(sys.argv[3])
    cells=list(M.SIZES) if cells==['all'] else cells
    job=[(c,r) for r in range(a,b) for c in cells]
    out=[];t=time.time()
    with ProcessPoolExecutor(3) as ex:
        out=list(ex.map(one,*zip(*job),chunksize=10))
    pd.DataFrame(out).to_pickle(f'/tmp/s/design/sim_{sys.argv[4]}.pkl'); print(len(out),time.time()-t)
