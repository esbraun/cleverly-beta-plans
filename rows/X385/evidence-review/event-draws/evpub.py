"""Event means through the public API: shown must equal 'ordinary interval and every hit paid'."""
import sys,warnings; warnings.filterwarnings("ignore")
import os; sys.path[:0]=[os.environ["RATIOS"]]
import collections,numpy as np
from multiprocessing import Pool
from evpaid import match,D,names
def one(a):
    kind,c,j=a; cell=D.CELLS[c]
    seed=[27010121,names.index(c),j] if kind=="fresh" else D.seed_of("x353-run",c,j)
    f=D.draw(cell,np.random.default_rng(seed))
    try: r=D.fit(cell,f)
    except Exception as e: return [(c,h,"failed",type(e).__name__,0,0) for h in D.HORIZONS]
    out=[]
    for h in D.HORIZONS:
        e=r.estimates[D.level_name(h)]; p=e._before_level or e
        k,m=match(f,r.fits[f"stay @ t={h}"],h)
        want=p.supplies_inference and k==m
        same=(not e.supplies_inference) or (e.ci==p.ci and e.std_error==p.std_error)
        cov=e.supplies_inference and e.ci[0]<=D.truth(cell,h)<=e.ci[1]
        g="no interval before" if not p.supplies_inference else "no hit" if not k else "paid" if k==m else "unpaid"
        out.append((c,h,g,"ok" if want==e.supplies_inference and same else "DIFFERENT",int(e.supplies_inference),int(cov)))
    return out
if __name__=="__main__":
    kind,lo,hi,*cs=sys.argv[1:]
    with Pool(4) as q:
        t=collections.Counter(); v=collections.Counter()
        for o in q.imap(one,[(kind,c,j) for c in cs for j in range(int(lo),int(hi))],chunksize=4):
            for x in o: t[x[:4]]+=1; v[x[:4]]+=x[5]
    for k in sorted(t): print(*k,v[k],t[k])
