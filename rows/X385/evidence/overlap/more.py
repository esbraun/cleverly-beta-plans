"""Predeclared extra draws, plus paired refits on the rare subsets.
Run after the main screens (for stress and ordinary extensions the inputs are independent).
"""
from pathlib import Path
import sys
import pandas as pd
import numpy as np
import screen as s
import extension as x
from prototype import P,old,install
from cleverly.estimators import TMLE
from cleverly.longitudinal import LTMLE
root=Path(__file__).parent
if 'extend' in sys.argv:
    for r in ('rule','shared','three','longfold'):s.run(r,0,2000)
if 'stress' in sys.argv:
    # Same fitter, change only RNG stream and risk.
    code=(root/'screen.py').read_text().replace('100000*thin','300000*thin').replace('(.006 if rng.random()<.5 else .06)','(.002)').replace("f'{route}-{thin}.csv'","f'stress{route}-{thin}.csv'")
    env={'__file__':str(root/'screen.py'),'__name__':'stress'}
    exec(code,env)
    for r in ['two','visits']:env['run'](r,1,1000)
if 'pairs' in sys.argv:
    path=root/'pairs.out'
    for f in sorted(root.glob('*-1.csv')):
        route=f.stem[:-2]
        if route.startswith(('stress','late','alllevels','hazard')):continue
        if path.exists() and any(a.startswith(route+' ') for a in path.read_text().splitlines()):continue
        d=pd.read_csv(f)
        if len(d)<1000:continue
        hit=d[(d.hit==1)&(d.keep==1)]
        bad=[]
        P.__post_init__=old
        TMLE._check_levels=LTMLE._check_levels=False
        for row in hit.itertuples():
            if route in s.routes:
                a=s.draw(route,1,row.i)
            else:
                a=x.draw(route,1,row.i)
            if not a[3] or a[5]!=row.cover or not np.allclose([a[7],a[8]],[row.psi,row.se],atol=1e-13,rtol=0):bad.append((row.i,a[6]))
        with path.open('a',newline='\n') as h:print(route,len(hit),bad,file=h)
        print(route,len(hit),len(bad),flush=True)
