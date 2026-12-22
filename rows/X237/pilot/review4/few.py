"""Few clusters, treated by row, cluster-level covariates, gate silent. few.py REPS"""
import sys; sys.path.insert(0,"/tmp/x237-review4")
import het,time,numpy as np,pandas as pd
from concurrent.futures import ProcessPoolExecutor
het.C.clear(); het.C.update({"J10x40-p2":(10,40,2,"het",False),"J12x100-p2":(12,100,2,"het",False),"J20x40-p3":(20,40,3,"het",False),"J30x20-p5":(30,20,5,"het",False),"add-J20x40-p3":(20,40,3,"add",False)})
if __name__=="__main__":
    with ProcessPoolExecutor(4) as ex:
        for c in het.C:
            d=pd.DataFrame([z for y in ex.map(het.one,[(c,i) for i in range(int(sys.argv[1]))],chunksize=8) for z in y]); d=d[~d.fire]
            for k,g in d.groupby("k",sort=False):
                h=g.hit.mean(); print(f"{c:14s} cols/J={(het.C[c][2]+1)/het.C[c][0]:.2f} {k} m={len(g)} cover={h:.3f}({(h*(1-h)/len(g))**.5:.3f}) SE/SD={np.sqrt((g.se**2).mean())/g.err.std():.3f} supp={(g.lab=='supported').mean():.2f} {g.row.value_counts(dropna=False).to_dict()}",flush=True)
