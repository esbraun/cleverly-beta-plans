"""Additional longitudinal fold-average stress. Fixed before run.
P(Y|A=0)=.15, P(Y|A=1)=.003, 3 of 5 policies retain a fair coin, two force 0.
Target .3*(.003-.15). Seeds 880385+i. Check separation by paired refit.
"""
from pathlib import Path
import numpy as np
from prototype import P,old,install
from cleverly.longitudinal import LTMLE
root=Path(__file__).parent
code=(root/'screen.py').read_text().replace('3851231+i+100000*thin','880385+i').replace('y=rng.binomial(1,p,n)','y=rng.binomial(1,np.where(a,.003,.15))').replace('e.ci[0]<=0<=','e.ci[0]<=.3*(.003-.15)<=')
env={'__file__':str(root/'screen.py'),'__name__':'stress'}
exec(code,env)
path=root/'foldstress.out'
start=len(path.read_text().splitlines()) if path.exists() else 0
with path.open('a',newline='\n') as h:
    for i in range(start,1000):
        a=env['draw']('longfold',1,i)
        if a[2] and a[3]:
            P.__post_init__=old
            LTMLE._check_levels=False
            b=env['draw']('longfold',1,i)
            LTMLE._check_levels=True
            install()
            if not b[3]:a[3:7]=b[3:7]
            else:assert a[5]==b[5] and a[8]==b[8]
        print(i,a[2],a[3],a[5],a[6],a[7],file=h,flush=True)
