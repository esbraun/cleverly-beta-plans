from itertools import combinations_with_replacement
from math import factorial
import numpy as np
from scipy.stats import t,norm

z=norm.isf(.025)
for k in range(2,7):
    q=t.isf(.025,max(1,k-2))
    j=np.array(list(combinations_with_replacement(range(21),k)))
    n=np.array([(j==i).sum(1) for i in range(21)]).T
    mult=factorial(k)/np.array([factorial(i) for i in range(k+1)])[n].prod(1)
    for decay in (0,.1,.2,.3):
        p=np.exp(-np.arange(21)*decay)
        p/=p.sum()
        prob=mult*p[j].prod(1)
        assert abs(prob.sum()-1)<1e-12
        mu=p@(np.arange(21)+1)/22
        for d in (.05,.15,.35):
            x=(1-d)*(j+1)/22
            err=abs(d+(1-d)*mu-x.mean(1))
            V=x.var(1,ddof=1)/k
            C=V*(k-1)/k
            S=np.sqrt(C)
            def extra(a):
                return np.maximum(0,d*d+2*a*d*S-a*a*C)
            old=q*q*(V+extra(z)/z**2)
            split=q*q*V+extra(z)
            revised=q*q*V+extra(q)
            truth=(err*0+x.mean(1)-(1-d)*mu)**2<=q*q*V+1e-13
            oracle=(d+q*np.sqrt(V))**2
            print(k,decay,d,round(float(prob[truth].sum()),5),*[round(float(prob[err**2<=h+1e-13].sum()),5) for h in (old,split,revised,oracle)])
