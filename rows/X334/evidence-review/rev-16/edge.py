import sys
sys.path.append('plans/rows/X334/evidence')
from flag_search import ns
from cleverly.inference._hidden import _reach
import numpy as np
from scipy.stats import binom
w=np.array([9e-9,1e-9]);m=np.ones(2);y=np.array([0.,1.])
print('reach shipped, search',_reach(w,m,y,.05)/2,ns.reach(w[None],m[None],y[None],(1-y)[None],2)[0])
threshold=1.3*(1+1e-9)
for a in [.69,np.nextafter(.69,np.inf),.690000002,.690000004]:
    print(a,np.sqrt(1+a),np.sqrt(1+a)>threshold)
for p in [.94,.945,.95]:
    s1=binom.cdf(944,1000,p)
    s2=binom.cdf(5669,6000,p)
    s3=binom.cdf(37799,40000,p)
    go=binom.cdf(5609,6000,p)
    print('p, P(read under .945) stages 1, 2 alone, adaptive',p,s1,s2,s1*(s2-go+go*s3))
