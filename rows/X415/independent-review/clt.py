import warnings; warnings.simplefilter('ignore')
import numpy as np
from tests.unit._continuous_longitudinal_support import CT_COLUMNS, simulate_ct
from cleverly.survival import ContinuousLongitudinalTMLE as T, CoxHazard
d=simulate_ct(300,3,end=20.0); cox=[CoxHazard('main')]
def f(d,u=1.): return T([8.*u,16.*u],regimens={'always':1,'never':0},reference='never',cross_fit=False,hazard_library=cox,visit_library=cox,censoring_library=cox,random_state=0).fit(d,**CT_COLUMNS)
a=f(d)
w=d.iloc[::-1].copy(); w['k']=w.id.rank(method='dense'); w=w.sort_values('id',kind='stable').drop(columns='k').reset_index(drop=True)
t=d.copy(); t.start*=8; t.stop*=8
for nm,b in (('rows reversed within each unit',f(w)),('time x8',f(t,8.))):
    u,z=list(a.estimates.values()),list(b.estimates.values())
    print(nm,len(u),len(z),max(max(abs(x.psi-y.psi),abs(x.std_error-y.std_error))/x.std_error for x,y in zip(u,z)),[x.inference for x in u]==[y.inference for y in z])
