from laws import *
from joblib import Parallel,delayed
f=mk(1,lambda s,v:expit(1.6+.2*s),lambda s,v:expit(1.8+.4*s),half,cont=True)
def one(j):
    d,q=f(np.random.default_rng([31,j]),200);return modes(d,q.sum(1),True,learner=LinearRegression(),opts=dict(q_bounds=(0,1)))
r=[z for z in Parallel(2)(delayed(one)(j) for j in range(150)) if not any(isinstance(v,str) for v in z.values())]
for m in("blend","ipw"):print(m,len(r),"spread of slope SE against the true matrix",np.nanstd([z[m][1][1]/z["truth"][1][1] for z in r]).round(3))
