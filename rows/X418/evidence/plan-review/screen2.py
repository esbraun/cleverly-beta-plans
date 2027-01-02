"""The screen of plan rev 1 with its own seeds, 8 to 39 clusters, 40 draws per cell, library d78172a3.
python screen2.py 0 SHARD 4 40 > rows  (library root on the path)"""
import sys,time,warnings,json,itertools
import numpy as np
from tests.studies import clustered_panel_laws as L, few_cluster_longitudinal_designs as S
from tests.studies import few_cluster_longitudinal_msm as M

def cells(big):
    for a in (0,5,8,10,11,12,20,4):
        for f,z,j,l in itertools.product(S.FAMILIES,("equal40","unequal40"),
                (8,12,20,30,39),
                M.LINKS if big and a==4 else ("auto",)):
            yield a,f,z,j,l

def run(cell,i,big):
    a,f,z,j,l=cell
    if l=="auto": l="identity" if a==4 else "plain"
    d=L.DESIGNS[a]
    seed=418927659000000000000+int(big)*10**15+grid.index(cell)*10**7+i
    frame=L.draw(d,j,z,seed)
    if l=="plain":
        truth=S.estimand_truths(d.name)
        names={e.name:e.kind for e in S.estimands(d.name) if not e.composed}
        model=S.subject(d,j,f,"estimated")
    else:
        t=M.coefficient_truths(d.name,l)
        truth={e.name:float(t[e.cause][M.terms(d).index(e.regimen)]) for e in M.estimands(d.name)}
        names=dict.fromkeys(truth,"msm_"+l)
        model=M.subject(d,j,f+"_estimated_"+l)
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        try: result=model.fit(frame,id=L.ID,**L.columns(d))
        except Exception as exc:
            return [dict(name=k,kind=v,lost=type(exc).__name__) for k,v in names.items()]
    out=[]
    for k,v in names.items():
        x=result.estimates[k]
        readings=[]
        for key in getattr(x,"_reading_sources",()) or (k,):
            p=result.estimates[key]
            for b in p._readings:
                num=b.shift if hasattr(b,"shift") else None if b.share is None else b.share*b.error
                se=p.plugin_std_error
                readings.append((b.where,b.followers,num/se if num is not None and se>0 else None))
        ci=x.ci if x.supplies_inference else None
        hit=int(ci[0]<=truth[k]<=ci[1]) if ci is not None and np.isfinite(ci).all() else None
        out.append(dict(name=k,kind=v,hit=hit,eff=x.effective_clusters,floor=x.estimand_floor,
          why=x.floor_reason,counts=readings,codes=[(b.code,b.where,b.count,b.line) for b in x.cautions],
          value=x.psi,truth=truth[k],status=str(x.inference),warnings=len(w)))
    return out

if __name__=="__main__":
    big,part,total,n=map(int,sys.argv[1:])
    grid=list(cells(big))
    assert 0<=part<total and 0<n<10**7 and big in (0,1)
    start=time.process_time()
    for h,c in enumerate(grid):
        for i in range((part-h*n)%total,n,total):
            print(json.dumps([c,i,run(c,i,big)],default=float),flush=True)
    print("CPU",time.process_time()-start,file=sys.stderr)
