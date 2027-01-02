import sys,time,warnings,json,itertools
import numpy as np
from tests.studies import clustered_panel_laws as L, few_cluster_longitudinal_designs as S
from tests.studies import few_cluster_longitudinal_msm as M

def cells():
    for a in (4,0,5,8,10,11,12,20):
        for f,z,j,l in itertools.product(S.FAMILIES,("equal40","unequal40"),
                (20,30,40), M.LINKS if a==4 else ("plain",)):
            yield a,f,z,j,l

grid=list(cells())
def run(cell,i,big):
    a,f,z,j,l=cell
    d=L.DESIGNS[a]
    seed=741826051129410000000+int(big)*10**15+grid.index(cell)*10**7+i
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
        except S.LongitudinalError as exc:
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
          value=x.psi,truth=truth[k],status=str(x.inference),warnings=len(w),notes=list(x.assumptions)))
    return out


def draw(mode,part):
    assert mode in ("smoke","confirm") and 0<=part<100
    for c in grid:
        start=time.process_time()
        for i in (range(3) if mode=="smoke" else range(part,1000,100)):
            print(json.dumps([c,i,run(c,i,mode=="confirm")],default=float),flush=True)
        print(c[-1],time.process_time()-start,file=sys.stderr,flush=True)

if __name__=="__main__":
    draw(sys.argv[1],int(sys.argv[2]))
