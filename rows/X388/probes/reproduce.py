"""Public fits with scaled nuisance inputs. Run from the workspace root."""
import warnings
import numpy as np
import pandas as pd
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from cleverly.estimators import TMLE
from cleverly.msm import MSM
from cleverly.effect_modification import EffectModification
from cleverly.bases import Modifiers, Linear

cases = dict(standard=(0,1), age=(50,10), sodium=(140,4), C=(37,.5),
             F=(98.2,.9), K=(310,.5), birth=(1950,10), year=(2015,3), days=(275,12))

def fit(kind,m,s,seed=388,**options):
    r=np.random.default_rng(seed)
    z,w=r.normal(size=(2,1200))
    a=r.binomial(1,.5,len(z))
    y=r.binomial(1,1/(1+np.exp(-(.3*w+.2*z+a*(.5+.4*z)))))
    d=pd.DataFrame(dict(Y=y,A=a,V=m+s*z,W=w))
    def learner():
        return make_pipeline(StandardScaler(),LogisticRegression())
    if kind=='msm':
        options.update(msm=MSM.linear(modifiers=('V',),link='logit'))
    else:
        options.update(effect_modification=EffectModification(Linear(['V']),Modifiers(['V']),'difference'))
    options.setdefault('cross_fit',False)
    return TMLE(random_state=3,simultaneous=False,outcome_learner=learner(),
        treatment_learner=learner(),**options).fit(d,outcome='Y',treatment='A',covariates=['V','W']).single()

if __name__=='__main__':
    for k in ['effect','msm']:
        for name,(m,s) in (cases|{str(u):(0,u) for u in (1e-12,1e-8,1e-4,1e4,1e8,1e12)}).items():
            with warnings.catch_warnings(record=True) as ws:
                try:
                    x=fit(k,m,s)
                    print(k,name,[(t,e.psi*(s if 'V' in t else 1)) for t,e in x.estimates.items()])
                except ValueError as exc:
                    print(k,name,str(exc),[str(w.message)[:70] for w in ws])
