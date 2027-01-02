# linear lasso near the kappa limit: CPU by binary share, coded and mid share at fixed width (independent data)
import time,numpy as np,warnings;warnings.filterwarnings('ignore')
from cleverly.learners.library import default_library
from sklearn.base import clone
l=dict(default_library('regression',random_state=0))['lasso']
def x(rng,n,kind,p):
    if kind=='binary': return (rng.random((n,p))<rng.uniform(.1,.5,p)).astype(float)
    if kind=='coded': return np.floor(rng.random((n,p))*rng.integers(3,33,p))
    if kind=='mid': return np.floor(rng.random((n,p))*72)
    if kind=='half': return np.hstack([x(rng,n,'binary',p//2),x(rng,n,'dense',p//2)])
    if kind=='onehot':
        g=rng.integers(0,8,(n,p//7));return np.hstack([(g==k).astype(float) for k in range(1,8)])[:,:p]
    return rng.standard_normal((n,p))
for n,p in ((501,320),(641,320)):
  for k in ('dense','mid','coded','half','binary','onehot'):
    r=[]
    for s in range(4):
        rng=np.random.default_rng([s,n,p]);X=x(rng,n,k,p);y=X[:,:8]@np.linspace(.6,-.4,8)/X[:,:8].std()+rng.standard_normal(n)
        a=time.process_time();clone(l).fit(X,y);r.append(time.process_time()-a)
    print(n,p,k,np.round(r,2),'median %.2f'%np.median(r),flush=True)
