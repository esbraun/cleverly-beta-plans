"""Discrete failure times with ties, no independent dropout, common administrative censoring."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'C'))
from follow import cl, look, inspect_result
import pandas as pd
import numpy as np
from sklearn.linear_model import LogisticRegression, LinearRegression

rng = np.random.default_rng(11)
n = int(sys.argv[1])
x = rng.normal(size=n)
a = rng.binomial(1,.5,n)
t = rng.geometric(.25-.1*a)
j = np.where(t>4,0,1+(rng.random(n)<.4))
f = pd.DataFrame(dict(a=a,x=x,t=np.minimum(t,4),j=j),index=rng.permutation(n)+100)
risks = [.6*(1-(1-h)**4) for h in [.25,.15]]
print('relapse risks at 4, difference, ratio',risks,risks[1]-risks[0],risks[1]/risks[0])
for grid in ['continuous',(1,2,3,4)]:
    s = cl.CausalStudy(f, design=cl.TimeToEvent(time='t',event='j', treatment='a',
        baseline=('x',),grid=grid,causes={1:'relapse',2:'death'}))
    def fit(restricted):
        target = cl.RegimeContrast({'treated':1,'control':0},reference='control',
            horizons=(2,4),**({'restricted_horizons':(4,)} if restricted else {}))
        opts = {} if grid=='continuous' else dict(outcome_learner=LinearRegression(),
            pseudo_learner=LinearRegression(),treatment_learner=LogisticRegression(),
            censoring_learner=LogisticRegression(), cross_fit=False)
        return s.estimate(target,random_state=11,**opts)
    r = look(str(grid),lambda:fit(True))
    if r is None: r=look('horizon only',lambda:fit(False))
    if r is None: continue
    look('keys',lambda:r.parameter_keys)
    look('RMST contrast',lambda:r.rmst('treated',4,versus='control').psi)
    look('risk ratio',lambda:r.ratio('cif_regimen[treated, relapse @ t=4]',
                                    'cif_regimen[control, relapse @ t=4]').psi)
    look('curve',lambda:r.curve())
    look('placebo',lambda:r.diagnostics.refute(
        estimand='ate_regimen[treated vs control, relapse @ t=4]', tests=('placebo',),
        random_state=11,n_replicates=2).summary())
    inspect_result(r,'curve',False)
