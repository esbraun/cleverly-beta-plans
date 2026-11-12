import sys, time, warnings, numpy as np, pandas as pd
from joblib import Parallel, delayed
def kap(d):
    d = d - d.mean(); m2 = np.mean(d**2); m4 = np.mean(d**4); return m4/m2**2
def rows_of(r, truth, names, seed):
    out=[]
    for nm in names:
        e = r[nm]; d = e.influence_curve; n = len(d); k = kap(d)
        out.append(dict(seed=seed, name=nm, est=e.psi, se=e.std_error, truth=truth[nm], kappa=k,
            nu_iid=2*n/(k-1), nu_reader=np.sum(d**2)**2/np.sum(d**4), scale=e.scale, log_psi=e.log_psi))
    return out
def one(study, seed):
    warnings.filterwarnings('ignore')
    if study=='composite':
        from tests.studies import canonical_composite_drtmle as C
        f, tr = C.draw_from_seed(C.THREE_ARM, 2000, seed)
        r = C.fit_cleverly(f, C.LAWS[C.THREE_ARM], simultaneous=False)
        return rows_of(r, tr, ['ey[high]','ey[low]','ey[mid]','ate[low vs high]','ate[mid vs high]'], seed)
    if study=='sdrtmle':
        from tests.studies import canonical_stratified_drtmle as D
        f, tr = D.draw_from_seed(D.SCENARIO, 2000, seed)
        r = D.fit_cleverly(f)
        return rows_of(r, tr, ['ey[1][V=2]','ey[0][V=2]','ate[V=2]','ate[V=0]'], seed)
def one2(study, seed):
    warnings.filterwarnings('ignore')
    if study=='logitmsm':
        from tests.studies import stratified_alternating_law as law
        from tests.studies.stratified_incremental_msm_properties import fit_msm
        f = law.sample(2000, seed); r = fit_msm(f); tr = law.truths('logit')
        return rows_of(r, tr, ['msm[a][V=2]','msm[W][V=2]','msm[(intercept)][V=2]','msm[a][V=0]'], seed)
    if study=='idmsm':
        from tests.studies import canonical_stratified_msm_identity as I
        f, tr = I.draw_from_seed(I.SCENARIO, 2000, seed); r = I.fit_cleverly(f)
        return rows_of(r, tr, ['msm[a][V=2]','msm[W][V=2]','msm[a][V=0]'], seed)
    if study=='marma':
        from tests.studies import canonical_multi_arm_mar_drtmle as M
        f, tr = M.draw_from_seed(M.SCENARIO, 2000, seed); r = M.fit_cleverly(f)
        return rows_of(r, tr, ['ate[low vs high]','ey[high]','ey[low]','ate[mid vs high]'], seed)
_one = one
def one(study, seed):
    return _one(study, seed) if study in ('composite','sdrtmle') else one2(study, seed)
if __name__=='__main__':
    study=sys.argv[1]; R=int(sys.argv[2])
    t=time.time()
    res = Parallel(n_jobs=4)(delayed(one)(study, 990000+s) for s in range(R))
    pd.DataFrame([x for r in res for x in r]).to_parquet(sys.argv[3])
    print('done', time.time()-t)
