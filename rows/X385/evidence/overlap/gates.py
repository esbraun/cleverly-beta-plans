"""Single-draw sensitivity from published sufficient statistics, after attack.py."""
from pathlib import Path
import pandas as pd
import numpy as np
from scipy.stats import t,beta
from tests.studies.x334_gates import cp
d=pd.read_csv(Path('tmle/tests/canonical/correlated_contrast_interval/gates.csv')).set_index('cell')
def read(s):return d.loc['policy_pair'+s]
n=4000
# Invert the published CP lower bound monotonically. Check the original reading.
def count(x):
    j=np.arange(1,n+1)
    hit=j[np.isclose(beta.ppf(.005,j,n-j+1),x,atol=1e-11,rtol=0)]
    k=int(hit.item())
    assert abs(cp(k,n).low-x)<1e-10
    return k
base=count(read('').value)
assert abs(cp(base,n).high-read('__ceiling').value)<1e-10
print('base',base,'one former hit now missing',cp(base-1,n))
for side in ('below','above'):
    k=count(read('__'+side).value)
    print(side,k,'adverse',cp(k+1,n).low)
u=read('__unflagged')
m=int(u['count'])
k=round(m*u.value)
print('unflagged',k,m,'new',k-1,m-1,cp(k-1,m-1).low)
print('reported',round(n*read('__reported').value)-1,n)
r=read('__length')
s=(r.upper-r.value)*np.sqrt(n)/t.isf(.005,n-1)
mu=(n*r.value-1)/(n-1)
sd=np.sqrt(((n-1)*s*s-n/(n-1)*(1-r.value)**2)/(n-2))
print('length',mu,mu+t.isf(.005,n-2)*sd/np.sqrt(n-1))
print('first 200 unchanged, flags',round(n*read('__flag_share').value))
