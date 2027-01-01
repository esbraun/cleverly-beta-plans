import sys,json,collections,warnings,os; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
from multiprocessing import Pool
from tests.studies import thin_node_supplement as E, canonical_thin_node_supplement as C
from cleverly.longitudinal import sequential as Q
from cleverly.longitudinal import estimator as X
def one(a):
    c,j=a; cell=E.CELLS[c]; h=3
    d=E.draw(cell,np.random.default_rng(E.seed_of(C.STREAM,c,j)))
    r=E.fit(cell,d); name=[k for k in r.estimates if "t=3" in k and k.startswith("risk")][0]
    e=r.estimates[name]; p=e._before_level; fit=[f for k,f in r.fits.items() if k.endswith("t=3")][0]
    if p is None or not p.supplies_inference: return (c,"other veto",0)
    paid=np.zeros(r.data.n,bool)
    for b in Q.boundary_cells(fit):
        if b.time==h and b.value==0 and b.order is not None and b.mass is not None: paid|=b.rows
    car=Q.boundary_coefficient(fit,h)!=0; why=set()
    for t,l,v,rows in Q._level_rows(r.data,fit):
        if v==1: why.add(f"ones at visit {t}"); continue
        out=(rows&car&~paid).sum()
        if out: why.add(f"zeros at visit {t}, {'all' if out==(rows&car).sum() else 'some'} rows outside")
    cov=p.ci[0]<=E.truth(cell,h)<=p.ci[1]
    return (c," + ".join(sorted(why)) or "paid",int(cov))
if __name__=="__main__":
    jobs=[]
    for c in ("light","rare","rare_mid","rare_high"):
        k=[]
        for i in range(0,E.CELLS[c].replicates,100):
            for line in open(f"{c}-{i}.jsonl"):
                _,j,rows=json.loads(line)
                if any(x["horizon"]==3 and x["arm"]=="rule" and x["status"]=="constant_node_plugin" for x in rows): k.append((c,j))
        jobs+=k[:150]
    t=collections.defaultdict(lambda:[0,0])
    with Pool(4) as q:
        for c,w,v in q.imap(one,jobs,chunksize=4): t[c,w][0]+=v; t[c,w][1]+=1
    for k in sorted(t): print(*k,t[k])
