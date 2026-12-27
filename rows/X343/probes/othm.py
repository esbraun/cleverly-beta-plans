import sys; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
import oth,laws,pandas as pd,time
from joblib import Parallel,delayed
t0=time.time(); N=int(sys.argv[1]); jobs=[]
for l in sys.argv[2].split(','):
    k,r=l.split('-',1)
    jobs+= [delayed(oth.hazone)(r,s) for s in range(N)] if k=='haz' else [delayed(oth.compzone)(l,s) for s in range(N)] if k=='cr' else [delayed(oth.end)(k,r,s) for s in range(N)]
t=pd.DataFrame(sum(Parallel(4)(jobs),[]))
if 'err' in t: print(t.err.value_counts().head())
t=t[t.coef>=0]; laws.show(t); print(time.time()-t0)
