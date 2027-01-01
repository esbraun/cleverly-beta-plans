"""Run from the checkout parent with the library on PYTHONPATH."""
import warnings
import numpy as np
import pandas as pd
from scipy.special import expit
from sklearn.linear_model import LogisticRegression
from cleverly.estimators.dose_response import DoseResponse, DoseResponseTMLE

def sample(i, n=500, m=60):
    r = np.random.default_rng([0x58423421, 0x12123456, 901, i+1, 421])
    w = r.normal(size=n)
    a = r.normal(2.5+.6*w, 1.2)
    y = r.binomial(1, expit(-1+.5*a-.08*a*a+.4*w))
    d = pd.DataFrame(dict(Y=y, A=a, W=w, wt=1.))
    e = d.iloc[r.choice(np.argsort(a)[n//10:9*n//10], m, replace=False)].copy()
    e['wt'] = 0.
    e['A'] += 1e-7
    return d, pd.concat([d,e], ignore_index=True)

def fit(d, bins=20, fraction=.25, details=False):
    lr = LogisticRegression(C=np.inf, max_iter=5000, tol=1e-10)
    with warnings.catch_warnings(record=True) as ws:
        warnings.simplefilter('always')
        result = DoseResponseTMLE(
            DoseResponse.spanning((1.,4.),3,fractions=(fraction,)),
            outcome_learner=lr, treatment_learner=lr, random_state=172942119,
            cross_fit=False, density_bins=bins
        ).fit(d,outcome='Y',treatment='A',covariates=['W'],weights='wt')
    if details:
        return result, [str(x.message) for x in ws]
    return list(result.estimates.values()), sorted({x.category.__name__ for x in ws})

def gaps(a,b):
    return (max(abs(x.psi-y.psi)/x.std_error for x,y in zip(a,b)),
            max(abs(y.std_error/x.std_error-1) for x,y in zip(a,b)))

if __name__ == '__main__':
    for i in range(8):
        d,e = sample(i)
        a,_ = fit(d)
        b,w = fit(e)
        print(i, *gaps(a,b), b[0].inference, b[0].support.label, w)
