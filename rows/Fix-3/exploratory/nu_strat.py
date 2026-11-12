import numpy as np
from scipy import stats
from tests.studies import stratified_law as law
n=2000
for name in ['ey[1][V=2]','ey[0][V=2]','ate[V=2]','att[V=2]','atc[V=2]','par[V=2]','ey[1][V=0]','ate[V=0]','ey[1]','ate']:
    d = law.eif(name); p = law.PROBS
    m2 = np.sum(p*d**2); m4 = np.sum(p*d**4)
    k = m4/m2**2
    nu = 2*n/(k-1)
    # skewness of D
    sk = np.sum(p*d**3)/m2**1.5
    print(f"{name:12s} truth={law.TRUTH[name]:.4f} kurt={k:7.2f} skew={sk:6.2f} nu_pop={nu:7.1f} t={stats.t.ppf(.975,nu):.4f} widen={stats.t.ppf(.975,nu)/1.959964-1:.4f}")
