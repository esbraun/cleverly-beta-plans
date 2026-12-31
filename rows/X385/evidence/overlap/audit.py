"""Paired validation of candidate restorations, including off-side causes.
Only a draw that agrees with the off fit can count as restored.
"""
import ast
from pathlib import Path
import numpy as np
import pandas as pd
import screen as s
import extension as x
from prototype import P,old
from cleverly.estimators import TMLE
from cleverly.longitudinal import LTMLE
root=Path(__file__).parent
path=root/'audit.out'
code=(root/'screen.py').read_text().replace('for v in np.unique(a)','for v in [0,l-1]')
def get(source):
    env={'__file__':str(root/'screen.py'),'__name__':'audit'}
    exec(source,env)
    return env['draw']
ordinary=get(code)
stress=get(code.replace('100000*thin','300000*thin').replace('(.006 if rng.random()<.5 else .06)','(.002)'))
P.__post_init__=old
TMLE._check_levels=LTMLE._check_levels=False
for route in ['latethree','stresstwo','stressvisits','hazard']:
    if path.exists() and any(a.startswith(route+' ') for a in path.read_text().splitlines()):continue
    d=pd.read_csv(root/(route+'-1.csv'))
    if len(d)<1000:continue
    hit=d[(d.hit==1)&(d.keep==1)]
    bad=[]
    for row in hit.itertuples():
        if route=='latethree':a=ordinary('three',1,row.i)
        elif route=='hazard':a=x.draw(route,1,row.i)
        else:a=stress(route[6:],1,row.i)
        if not a[3] or a[5]!=row.cover or not np.allclose([a[7],a[8]],[row.psi,row.se],atol=1e-13,rtol=0):bad.append((row.i,a[6]))
    with path.open('a',newline='\n') as h:print(route,len(hit),bad,file=h)
    print(route,len(hit),len(bad),flush=True)
