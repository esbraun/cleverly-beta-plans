"""Independently size the dense design and the refusal's suggested retry."""
import re,numpy as np
from unittest.mock import patch
from sklearn.linear_model import LogisticRegression
from cleverly.learners import density as den,Folds
from cleverly.exceptions import MethodConfigurationError
a=np.r_[np.linspace(-2,2,1000),9.]
w=np.r_[np.ones(1000),0.]
x=a[:,None]**2
def size(k):
    edges=den.bin_edges(a[:-1],k)
    bins=np.clip(np.digitize(a[:-1],edges)-1,0,len(edges)-2)
    return den._long_expansion(x[:-1],bins,len(edges)-2)[0].nbytes
for k in [20,12]:
    for adjust in [-1,1]:
        free=size(k)+adjust
        with patch.object(den,'available_memory',lambda:free):
            for preview in [True,False]:
                args=[a,w,Folds.single(len(a))]
                if not preview: args.insert(0,x)
                fn=den.plan_conditional_density if preview else den.fit_conditional_density
                try:
                    fn(LogisticRegression(max_iter=500),*args,n_bins=k,**({'n_covariates':1} if preview else {}))
                    assert adjust>0
                    print(k,free,preview,'accepted')
                except MethodConfigurationError as e:
                    assert adjust<0
                    retry=int(re.search(r'Pass density_bins=(\d+)',str(e))[1])
                    assert size(retry)<=free//2<size(retry+1)
                    print(k,free,preview,'refused, retry',retry,size(retry))
