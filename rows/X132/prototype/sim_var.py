import numpy as np
from scipy.stats import chi2
rng=np.random.default_rng(1)
def run(E, J=10, pi=0.05, reps=20000):
    nb=int(E/pi); n=nb*J
    crit=chi2.ppf(0.95,J)
    rp=rn=0
    for _ in range(reps):
        A=rng.random((J,nb))<pi
        x=A/pi-1
        m=x.sum(1)
        v1=nb*(1-pi)/pi
        v2=(x**2).sum(1)
        rp+= (m**2/v1).sum()>crit
        with np.errstate(divide='ignore'):
            rn+= (m**2/v2).sum()>crit
    return rp/reps, rn/reps
for E in (5,10,20,40):
    print(E, run(E))
