"""D4. X369's rev3/mixed.py design: a fixed regimen beside a fitted one, against its fit alone. Usage: mixed369.py out first last"""
import sys,json,warnings
import numpy as np,pandas as pd
from sklearn.linear_model import LogisticRegression
from cleverly.interventions import FittedPolicy,ModifiedPolicy
from cleverly.longitudinal import LTMLE,DynamicRegimen
warnings.filterwarnings('ignore')
p=FittedPolicy('p',fit=lambda f:ModifiedPolicy('one',apply=lambda a,h:np.ones(len(a)),policy_kind='known'),target='fold_average')
with open(sys.argv[1],'w') as out:
    for seed in range(int(sys.argv[2]),int(sys.argv[3])):
        rng=np.random.default_rng(seed);J=10;n=80
        d=pd.DataFrame(dict(id=np.repeat(np.arange(J),8),W=rng.normal(size=n),A=rng.integers(2,size=n),Y=rng.binomial(1,.08,n)))
        def run(pair):
            reg=[DynamicRegimen('fixed',(0,))]+([DynamicRegimen('q',(p,))] if pair else [])
            r=LTMLE(reg,outcome_learner=LogisticRegression(),treatment_learner=LogisticRegression(),n_folds=2,random_state=0,simultaneous=False,cluster_variance='jackknife').fit(d,outcome='Y',baseline=['W'],treatment=['A'],id='id')
            e=r['ey_regimen[fixed]']
            return [bool(r.converged),float(e.std_error) if e.supplies_inference else None,str(e.inference)]
        try: row=[run(True),run(False)]
        except Exception as err: row=[f'{type(err).__name__} {str(err)[:90]}']
        print(json.dumps([seed,*row]),file=out,flush=True)
