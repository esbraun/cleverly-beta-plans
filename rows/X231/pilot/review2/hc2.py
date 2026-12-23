import numpy as np
from cleverly.inference.cluster import influence_variance
rng=np.random.default_rng(3);n=40;a=np.r_[np.zeros(6),np.ones(34)];z=a-a.mean();e=rng.normal(size=n);y=a+e;y=y-y.mean();b=z@y/(z@z);r=y-z*b;G=z@z/n
h=z*z/(z@z);ic=z*r/G/np.sqrt(1-h);hc2=((z*r)**2/(1-h)).sum()/(z@z)**2
print('reported/HC2(slope hat z z/zz)',influence_variance(ic)/hc2,'n/(n-1)',n/(n-1),'mean(ic)',ic.mean())
hf=h+1/n; print('reported/HC2(full hat matrix, intercept incl.)',influence_variance(ic)/(((z*r)**2/(1-hf)).sum()/(z@z)**2))
# expected reported variance, V_i=M_iV, V=1
M=h;P=np.eye(n)-np.outer(M,np.ones(n));C=P@np.diag(M)@P.T;f=(1-M)**-.5
T=np.diag(f)-np.ones((n,1))*f/n;print('E reported/V (ddof=1, centred)',n/(n-1)*np.sum((T@C)*T),'plain sum',np.sum(f*f*np.diag(C)))
