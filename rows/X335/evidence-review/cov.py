"""Draws of one cell at a lower cumulative bound. Args: cell, LOW, draws, offset, out."""
import sys, numpy as np, pandas as pd
import regimen_copy as R, run_copy as C
from multiprocessing import Pool
R.LOW=float(sys.argv[2])
if __name__=="__main__":
    with Pool(4) as p:
        r=[x for x in p.imap_unordered(C.one,[(sys.argv[1],i) for i in range(int(sys.argv[4]),int(sys.argv[4])+int(sys.argv[3]))],chunksize=4)]
    print("failed",sum(x is None for x in r)); pd.DataFrame([x for x in r if x]).to_csv(sys.argv[5],index=False)
