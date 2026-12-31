"""Replay raw successes and the largest expansion losses in five-fold fits."""
import inspect
import numpy as np
import pandas as pd
from scipy.special import expit
from cleverly.estimators.serialize import dumps, loads
from challenge import r, oracle, kernel, here, coverx, settings

core=kernel()
data=pd.read_csv(here/('amend-'+core+'.csv'))
r.done=1
source=inspect.getsource(coverx.one).replace(".single()['ate']",'.single()').replace('lo,hi=r.ci','return r')
ns=vars(coverx).copy()
exec(source,ns)
def fit(j,i):
    result=ns['one'](*settings[j][1:-1],int(i))
    assert not isinstance(result,tuple),result
    return result

def snapshot(x):
    st=r.st.fitted_stack(x)
    v=[x[k].psi for k in ('ey0','ey1','ate')]+list(x['ate'].ci)
    return (np.array(v).tobytes(),st.theta.tobytes(),st.problem.targeted(st.theta).tobytes(),
            r.st.corrected_curves(st.problem,st.theta).curves.tobytes(),x['ate'].inference)

raw={(j,i):snapshot(fit(j,i)) for j in range(3)
     for i in data.loc[(data.law==j)&(data.k==0)&(data.status=='ok'),'seed']}
r.install()
for key,value in raw.items():
    assert snapshot(fit(*key))==value
print('parent parity',len(raw))
for j in range(3):
    rows=data[data.law==j]
    assert len(rows)==settings[j][-1]
    seed=rows.loc[rows.gap.idxmax(),'seed']
    fit0=fit(j,seed)
    persisted=loads(dumps(fit0))
    assert snapshot(fit0)==snapshot(persisted)
    st=r.st.fitted_stack(persisted)
    pr=st.problem
    assert st.targeted_mismatch<=1e-10
    errs=[]
    record=persisted.nuisance.diagnostics['stack']
    for (arm,k),(m,s,b) in pr.maps.items():
        state=pr._arm_state(st.theta,arm,k)
        v=pr.arms[arm].basis(state.q)[:,1]
        train=pr.training[k].astype(bool)
        indicator=pr.arms[arm].indicator
        truth=oracle(v[train],indicator[train],pr.mass[train],3,v)
        rawp=expit(pr.arms[arm].basis(state.q)@record.mechanism[arm][k])
        errs.append((s,np.std(v[~train])/s,max(abs(state.mechanism-truth)),max(abs(rawp-truth))))
    print('law seed gap mismatch',j,seed,rows.gap.max(),st.targeted_mismatch,'min/max',np.min(errs,axis=0),np.max(errs,axis=0))
    assert np.max(errs,axis=0)[2]<1e-10
    # Exchange only scales, keeping the fitted coefficients fixed.
    key1=min(pr.maps,key=lambda t:pr.maps[t][1])
    m,s,b=pr.maps[key1]
    original=pr._arm_state(st.theta,*key1).mechanism
    pr.maps[key1]=(m,max(t[1] for t in pr.maps.values()),b)
    change=max(abs(original-pr._arm_state(st.theta,*key1).mechanism))
    print('wrong scale',change)
    assert change>1e-5
