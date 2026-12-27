import sys; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
import surv,laws,pandas as pd,time
from joblib import Parallel,delayed
t0=time.time()
t=pd.DataFrame(sum(Parallel(4)(delayed(surv.one)(l,s) for l in sys.argv[2].split(',') for s in range(int(sys.argv[1]))),[]))
if 'err' in t: print(t.err.value_counts().head())
t=t[t.coef>=0]; laws.show(t); laws.ALL=True; laws.show(t); print(time.time()-t0)
