from reproduce import *
from cleverly.exceptions import DataError
from pathlib import Path
import time
start=time.process_time()
with Path(__file__).with_suffix('.txt').open('w',newline='\n') as f:
    for k in ['effect','msm']:
        for name,(m,s) in cases.items():
            count=0
            for seed in range(388,398):
                with warnings.catch_warnings(record=True) as ws:
                    try:
                        x=fit(k,m,s,seed)
                        e=list(x.estimates.values())[-1]
                        if seed==388:
                            print(k,name,e.psi,e.ci,e.support.label,[type(w.message).__name__ for w in ws],file=f)
                    except DataError as exc:
                        assert 'collinear' in str(exc) and not ws
                        count+=1
            print(k,name,count,'/10 refused',file=f,flush=True)
    print('CPU seconds',time.process_time()-start,file=f)
