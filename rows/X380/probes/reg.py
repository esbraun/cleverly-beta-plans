import sys,os; os.environ["OPENBLAS_NUM_THREADS"]="1"
sys.path[:0]=[__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'.']
import numpy as np
from joblib import Parallel, delayed
KEEP=["main","none","T0","T0.01","T0.04","T0.1"]
def run(st,cell,x):
    import cand,trans; from importlib import import_module
    S=import_module("tests.studies."+st); Lw=import_module("tests.studies."+st+"_law")
    cand.ACTIVE={k:cand.MODES[k] for k in KEEP}; cand.OUT.clear()
    law=S.CELLS[cell].law
    try: Lw.fit(law,Lw.draw(law,S.sample_rng(cell,x,0)))
    except Exception as e: 
        if not cand.OUT: return cell,repr(e)[:90]
    return cell,[(o["modes"],o["stats"]) for o in cand.OUT]
if __name__=="__main__":
    from importlib import import_module
    N=int(sys.argv[1])
    for st in ("projection_thin_cells","replicate_thin_projections"):
        S=import_module("tests.studies."+st)
        out=Parallel(n_jobs=3)(delayed(run)(st,c,x) for c in S.CELLS for x in range(N))
        print(st)
        for c in S.CELLS:
            r=[o for k,o in out if k==c and not isinstance(o,str)]; bad=[o for k,o in out if k==c and isinstance(o,str)]
            def d(m): return max((np.nanmax(np.abs(a[m]["se"]/np.where(a["main"]["se"]>0,a["main"]["se"],np.nan)-1)) for q in r for a,_ in q),default=np.nan)
            def l(m): return max((a[m]["lost"].max() for q in r for a,_ in q),default=np.nan)
            corr=max((np.nanmax(a["main"]["se"]/a["none"]["se"]) for q in r for a,_ in q),default=np.nan)
            nm=max((s["norm"] for q in r for _,ss in q for s in ss),default=0)
            print(f"  {c:22s} fits {len(r)} bad {len(bad)} {bad[:1]} main/none {corr:.3f} norm {nm:.2f} |rel| T0 {d('T0'):.1e} T.01 {d('T0.01'):.1e} T.04 {d('T0.04'):.1e} T.1 {d('T0.1'):.1e} lost main {l('main'):.3f} .01 {l('T0.01'):.3f} .04 {l('T0.04'):.3f} .1 {l('T0.1'):.3f}")
