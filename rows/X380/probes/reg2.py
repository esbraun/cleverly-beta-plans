import sys,os; os.environ["OPENBLAS_NUM_THREADS"]="1"; sys.path[:0]=[__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'.']
import numpy as np
from joblib import Parallel, delayed
from importlib import import_module
def run(st,cell,x):
    import cand,proto; from importlib import import_module
    S=import_module("tests.studies."+st); Lw=import_module("tests.studies."+st+"_law")
    cand.ACTIVE={"main":cand.MODES["main"],"P":(proto.transport,0)}; cand.OUT.clear()
    proto.CAP=.04
    try: Lw.fit(S.CELLS[cell].law,Lw.draw(S.CELLS[cell].law,S.sample_rng(cell,x,0)))
    except Exception: pass
    return cell,[(o["modes"]["main"]["se"],o["modes"]["P"]["se"],o["modes"]["main"]["lost"],o["modes"]["P"]["lost"]) for o in cand.OUT]
C=[("projection_thin_cells",c) for c in ("packed_weighted","packed_ltmle","dense50_ltmle","dense100_ltmle","rows_ltmle","rows_hazard","rows_competing","packed_joint","regimen_gap")]+[("replicate_thin_projections",c) for c in ("proj_fill","ltmle_jkn","msm_boot")]
N=int(sys.argv[1]); out=Parallel(n_jobs=4)(delayed(run)(s,c,x) for s,c in C for x in range(N))
for s,c in C:
    r=[o for k,o in out if k==c and o]; k=len(r[0]); 
    a=np.array([np.concatenate([q[0] for q in o]) for o in r]); b=np.array([np.concatenate([q[1] for q in o]) for o in r]); l=np.array([np.concatenate([q[3]-q[2] for q in o]) for o in r])
    print(f"{c:18s} n={len(r)} rms ratio by coef {np.round(np.sqrt((b**2).mean(0)/(a**2).mean(0))-1,5)} largest |change| {np.abs(b/a-1).max():.4f} largest new loss {l.max():.4f} fits with loss>1% {np.mean((l>.01).any(1)):.4f}")
