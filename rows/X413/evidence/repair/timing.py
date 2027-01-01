"""Counterbalance order within pairs and use CPU time on the review fixture."""
import check
from pathlib import Path
import time
import numpy as np
src=(Path(__file__).resolve().parents[1]/'build-review-2'/'small.py').read_text()
exec(src.split('on();off();')[0])
on();off()
pairs=[]
for i in range(40):
    pair=[]
    for fn in ((off,on) if i%2 else (on,off)):
        t=time.process_time_ns()
        fn()
        pair.append((time.process_time_ns()-t)/1e6)
    pairs.append(pair[::-1] if i%2 else pair)
a,b=np.array(pairs).T
print('CPU ms median on, off', np.median(a),np.median(b))
print('paired median percent',np.median(100*(a/b-1)),'mean percent',100*(a.mean()/b.mean()-1))
print('paired ms',np.round(a-b,2))
