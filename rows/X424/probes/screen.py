"""Review laws. Run with X399/independent-plan-review on PYTHONPATH."""
import sys, warnings
from unittest.mock import patch
from dataclasses import replace
import numpy as np
import pandas as pd
import cover as c
import fix
from cleverly.inference import results as res
from cleverly.estimators.serialize import dumps, loads


def sample(name, i):
    law = dict(c.L['ordinary' if name=='complete' else name], t=0.)
    if name=='complete':
        law.update(g=[.4,.004], pi=np.ones((2,2)))
    rng = np.random.default_rng([399,77002,c.SEED.get(name,124),i])
    w = rng.choice(2,2000,p=law['pw'])
    a = rng.binomial(1,np.array(law['g'])[w])
    r = rng.binomial(1,np.array(law['pi'])[a,w])
    y = rng.binomial(1,np.array(law['q'])[a,w])
    return pd.DataFrame(dict(A=a,R=r,Y=np.where(r,y,np.nan),W=w)), c.means(law)['paf']


def fit(name,i,route='plain'):
    d,t = sample(name,i)
    opts = dict(cross_fit=route in ('fold','stack','repeat'), n_folds=5,
                repeats=3 if route=='repeat' else 1, cv_evaluation=route=='fold')
    args = {} if name=='complete' else dict(delta='R')
    if route=='reverse':
        d = d.iloc[::-1].reset_index(drop=True)
    if route in ('weight','scaled','id','strata'):
        k = np.arange(len(d))
        d['Z'] = dict(id=k//4,strata=k%2).get(route,(k%13!=0)*(37. if route=='scaled' else 1.))
        args[route if route in ('id','strata') else 'weights']='Z'
    with warnings.catch_warnings(record=True) as notes:
        warnings.simplefilter('always')
        f = c.TMLE(outcome_learner=c.ix(), treatment_learner=c.lr(),
                   missingness_learner=c.ix(), simultaneous=False, random_state=i,
                   estimands=('par','paf'),**opts).fit(
                   d,outcome='Y',treatment='A',covariates=['W','Z'] if route=='strata' else ['W'],**args).single()
    return f,t,sorted(set(w.category.__name__ for w in notes))


original = res.attributable
def bind(e,arm,nat,B,O,**kw):
    old = original(e,arm,nat,B,O,**kw)
    if e.scale!='fraction' or old._contrast is None or kw.get('fold'):
        return old
    g = nat.chances[0]
    nt = replace(nat, tilt=np.zeros(g.shape[1]),kappa=np.ones_like(g))
    new = fix.ratio_variance(arm,nt,e.alpha,(-1/O,B/O**2))[0]
    alt = replace(old,_contrast=replace(old._contrast,bound=new))
    pairs.append((old,alt,B,O))
    return alt


if __name__=='__main__':
    with patch.object(res,'attributable',bind):
        for law in ('ordinary','complete','few','ref_p2'):
            rows=[]
            for i in range(int(sys.argv[1])):
                pairs=[]
                f,t,notes=fit(law,i)
                e,b,B,O=pairs[0]
                b=f["paf"]
                with patch.object(res,"attributable",original):
                    e=fit(law,i)[0]["paf"]
                l,h=e.plugin_interval
                u,v=b.plugin_interval
                moved=b.std_error>e.std_error+1e-12
                rows.append((moved,l<=t<=h,u<=t<=v,h-l,v-u))
                if i==5 or (moved and sum(r[0] for r in rows)==1):
                    print(law,i,t,e.psi,B,O,l,h,u,v,e.support.label,e.inference,notes)
            print(law,np.mean(rows,axis=0),flush=True)
