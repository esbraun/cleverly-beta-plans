import sys; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
import pandas as pd, time
from joblib import Parallel, delayed
import pt
if __name__=='__main__':
    t0=time.time()
    R=Parallel(4)(delayed(pt.one)(k,l,s) for k in sys.argv[2].split(',') for l in sys.argv[3].split(',') for s in range(int(sys.argv[1])))
    t=pd.DataFrame(R); 
    if 'err' in t: print(t.err.value_counts())
    t=t[t.shown.notna()]; import laws; laws.show(t); print(time.time()-t0)
