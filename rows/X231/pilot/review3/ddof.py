"""V_i=M_iV with unequal leverage: expected reported variance over V vs n/(n-1); clustered analogue has its re-centring term."""
import numpy as np
def E(h):
    n=len(h);P=np.eye(n)-np.outer(h,np.ones(n));C=P@np.diag(h)@P.T;f=(1-h)**-.5
    T=np.diag(f)-np.ones((n,1))*f/n
    return n/(n-1)*np.sum((T@C)*T),np.sum(f*f*np.diag(C)),n/(n-1)
rng=np.random.default_rng(3)
for nm,z in (('equal leverage n=40',np.r_[-np.ones(20),np.ones(20)]),('6 thin of 40 centred binary',np.r_[np.zeros(6),np.ones(34)]-34/40),('K=6 cell in n=40, 3:3',np.r_[-np.ones(3),np.ones(3),np.zeros(34)]),('K=6 cell 1:5 within-cell centred',np.r_[-5/6,np.ones(5)/6,np.zeros(34)]),('continuous n=40',rng.normal(size=40)),('continuous n=2000',rng.normal(size=2000))):
    a,b,c=E(z*z/(z@z));print(f'{nm}: reported/V {a:.10f}  plain {b:.12f}  n/(n-1) {c:.10f}  relative gap {a/c-1:.1e}')
