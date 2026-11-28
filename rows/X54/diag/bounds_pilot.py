import sys, warnings, numpy as np, pandas as pd, time
from concurrent.futures import ProcessPoolExecutor
import tests.studies.few_cluster_floor_tmle as m
LAW="unequal_informative"
def one(args):
    fit,J,rep,gb=args
    frame=m.draw(LAW,J,m.draw_seed(LAW,J,rep,"pilot"))
    fr=m._frame(fit,LAW,J,rep,frame,"pilot")
    try:
        e=m.fit_estimate(fit,fr,J,g_bounds=gb)
        return fit,J,rep,str(gb),e.psi,e.std_error
    except Exception as ex:
        return fit,J,rep,str(gb),np.nan,np.nan
if __name__=="__main__":
    R=int(sys.argv[1]); Js=[int(x) for x in sys.argv[2].split(",")]
    fits=sys.argv[3].split(",")
    tasks=[(f,J,r,gb) for f in fits for J in Js for r in range(R) for gb in [m.G_BOUNDS,(0.01,0.99),"auto"]]
    t=time.time()
    with ProcessPoolExecutor(4) as ex: out=list(ex.map(one,tasks,chunksize=8))
    df=pd.DataFrame(out,columns=["fit","J","rep","gb","psi","se"])
    df.to_csv(sys.argv[4],index=False); print("secs",time.time()-t)
