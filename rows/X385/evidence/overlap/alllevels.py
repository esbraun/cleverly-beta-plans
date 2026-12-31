"""Extra three-level check. Same design as three, but all levels contribute.
Seed 49385+i+100000*thin. Compare 2*S to (.45,.45,.10) in both strata.
1000 ordinary and 1000 thin. Confirm every rescued candidate on its off fit.
"""
from pathlib import Path
import numpy as np
from prototype import P,old,install
from cleverly.estimators import TMLE
root=Path(__file__).parent
code=(root/'screen.py').read_text().replace('3851231+i','49385+i').replace("if route=='shared' else Static(0)","if route=='three' else Static(0)").replace('np.column_stack([1-z,z])','np.tile([.45,.45,.1],(len(h),1))')
env={'__file__':str(root/'screen.py'),'__name__':'alllevels'}
exec(code,env)
for thin in (0,1):
    path=root/f'alllevels-{thin}.csv'
    start=len(path.read_text().splitlines())-1 if path.exists() else 0
    with path.open('a',newline='\n') as h:
        if not path.stat().st_size:print('i,p,hit,keep,clean,cover,reason,psi,se,scale,held',file=h)
        for i in range(start,1000):
            a=env['draw']('three',thin,i)
            if a[2] and a[3]:
                P.__post_init__=old
                TMLE._check_levels=False
                b=env['draw']('three',thin,i)
                TMLE._check_levels=True
                install()
                if not b[3]:a[3:7]=b[3:7]
                else:assert a[5]==b[5] and np.isclose(a[8],b[8],rtol=0,atol=1e-12)
            print(*a,file=h,sep=',',flush=True)
    print(thin,flush=True)
