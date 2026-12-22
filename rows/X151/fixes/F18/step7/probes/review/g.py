import os,pickle,numpy as np,cleverly
import tests.studies.sparse_arm_support as T
from multiprocessing import Pool
S=os.environ['S']
def job(a):
    try: return a,T.one_rep(T.BY_NAME[a[0]],a[1])
    except Exception as e: return a,repr(e)[:300]
if __name__=='__main__':
    print(cleverly.__file__)
    d=pickle.load(open(f'{S}/ir/d.pkl','rb')); jobs=[]
    for c in T.CELLS:
        if c.kind in('sl','sl_scale','scale32'): continue
        k=12 if c.name=='ct_equal100' else 3
        lab=np.where((d[c.name]['lab']==1).any(1))[0]
        jobs+=[(c.name,int(i)) for i in set(range(k))|set(lab[:k])]
    with Pool(3) as P: res=P.map(job,jobs)
    bad={}; n=0; mx=0
    for (c,r),o in res:
        if isinstance(o,str): bad.setdefault(c,[]).append(o); continue
        for j,e in enumerate(T.BY_NAME[c].estimands):
            n+=1
            for f in ('psi','lo','hi','df','lab','sup','c_lab','c_fac','shift','parity'):
                a,b=o[e][f],d[c][f][r,j]
                dd=0 if (a==b or (np.isnan(a) and np.isnan(b))) else abs(a-b); mx=max(mx,dd if np.isfinite(dd) else 9e9)
                if not dd<1e-9: bad.setdefault((c,e,f),[]).append((r,a,b))
    print('fits',n,'reps',len(jobs),'max diff',mx); print({k:v[:2] for k,v in bad.items()})
