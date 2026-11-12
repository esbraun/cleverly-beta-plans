import sys, numpy as np, pandas as pd
from joblib import Parallel, delayed
from tests.studies import stratified_law as law
from tests.studies.canonical_stratified_tmle import fit_cleverly
NAMES = ['ey[1][V=2]','ey[0][V=2]','ate[V=2]','atc[V=2]','ey[1][V=0]','ate[V=0]','ey[1]','ate']
def kap(d):
    d = d - d.mean(); m2 = np.mean(d**2); m4 = np.mean(d**4); return m4/m2**2
def one(seed, crossfit):
    f = law.sample(2000, seed)
    r = fit_cleverly(f, estimands=("ey","ate","att","atc","par"), cross_fit=crossfit)
    out=[]
    for nm in NAMES:
        e = r[nm]; d = e.influence_curve; n = len(d)
        k = kap(d)
        out.append(dict(seed=seed, name=nm, est=e.psi, se=e.std_error, truth=law.TRUTH[nm], kappa=k,
            nu_iid=2*n/(k-1), nu_reader=np.sum(d**2)**2/np.sum(d**4), nnz=int(np.sum(d!=0))))
    return out
if __name__=='__main__':
    R=int(sys.argv[1]); cf = sys.argv[2]=='cf'
    rows = Parallel(n_jobs=4)(delayed(one)(777000+s, cf) for s in range(R))
    df = pd.DataFrame([x for r in rows for x in r]); df.to_parquet(sys.argv[3])
