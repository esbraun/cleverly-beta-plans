"""Does any number of a clustered several-visit fit depend on the 628 floors? Same fits with every floor set to 3, 30 cluster bootstrap refits.
python floorless.py  (library root)"""
import os,sys,warnings
os.environ["OMP_NUM_THREADS"]="1"; sys.path[:0]=["src","."]; warnings.simplefilter("ignore")
from unittest.mock import patch
from tests.studies import clustered_panel_laws as L, few_cluster_longitudinal_designs as S, few_cluster_longitudinal_msm as M
import cleverly._inference_status as I
name="estimand_interval_floor"
low=lambda *a,**k:(3,I.FEW_CLUSTER_ESTIMAND_STATUS,None)
def fit(a,J,f):
    d=L.DESIGNS[a]; m=S.subject(d,J,f,"estimated") if a!=4 else M.subject(d,J,f+"_estimated_identity")
    m.n_bootstrap=30
    return m.fit(L.draw(d,J,"equal40",41892768_0000+a*100+J),id=L.ID,**L.columns(d))
def sig(r):
    E=r.estimates
    return ({n:(e.psi,e.variance,e.ci if e.supplies_inference else None,e.supplies_inference,e.reference_df,[(c.code,c.count) for c in e.cautions if c.code!="few_clusters"],getattr(e.bootstrap,"ci",None)) for n,e in E.items()},
            {n:(e.inference,getattr(e.bootstrap,"below_floor",None),[c.line for c in e.cautions if c.code=="few_clusters"]) for n,e in E.items()})
import contextlib
@contextlib.contextmanager
def floorless():
    with contextlib.ExitStack() as s:
        for m in list(sys.modules.values()):
            if getattr(m,"__name__","").startswith("cleverly") and hasattr(m,name): s.enter_context(patch.object(m,name,low))
        yield
for a,J,f in ((0,20,"ltmle_in_sample"),(5,25,"ltmle_cross_fitted"),(8,12,"ltmle_in_sample"),(4,25,"ltmle_in_sample"),(10,30,"ltmle_in_sample")):
    try:
        x=sig(fit(a,J,f))
        with floorless(): y=sig(fit(a,J,f))
    except Exception as e: print(a,J,f,type(e).__name__,str(e)[:150]); continue
    d={n:(x[1][n],y[1][n]) for n in x[1] if x[1][n]!=y[1][n]}
    print("design",a,"clusters",J,f,"| numbers, intervals, other cautions and bootstrap limits equal:",x[0]==y[0],"| names that differ:",len(d),"of",len(x[1]),next(iter(d.values()),None))
