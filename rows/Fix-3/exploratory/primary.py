import pandas as pd, numpy as np
from scipy import stats
def read(d, est, impl_prefix='cleverly'):
    r = pd.read_parquet(f'tests/canonical/{d}/replicates.parquet')
    s = r[(r.estimand==est)&(r.implementation.str.startswith(impl_prefix))]
    return s
def report(s, label, lo=0.0, hi=1.0):
    e,se,t = s.estimate.values, s.std_error.values, s.truth.values
    out=[]
    for df in [None, 50, 20]:
        q = 1.959964 if df is None else stats.t.ppf(.975, df)
        cid = np.mean(np.abs(e-t)<=q*se)
        x = (e-lo)/(hi-lo); xt=(t-lo)/(hi-lo)
        le = np.log(x/(1-x)); lt=np.log(xt/(1-xt)); lse = se/((hi-lo)*x*(1-x))
        clg = np.mean(np.abs(le-lt)<=q*lse)
        out.append(f"df={df}: id {cid:.4f} logit {clg:.4f}")
    print(f"{label:40s} truth={t[0]:.4f} R={len(s)} se_ratio={se.mean()/e.std(ddof=1):.3f} | "+' | '.join(out))
for impl in ['cleverly','tmle3']:
    report(read('tmle3_stratified','ey[1][V=2]',impl), f'strat {impl} ey1 V2')
for impl in ['cleverly','drtmle']:
    report(read('drtmle_stratified','ey[1][V=2]',impl), f'drt {impl} ey1 V2')
    report(read('drtmle_stratified','ey[0][V=2]',impl), f'drt {impl} ey0 V2')
    report(read('drtmle_stratified','ate[V=2]',impl), f'drt {impl} ate V2',-1,1)
for impl in ['cleverly','drtmle']:
    r = pd.read_parquet('tests/canonical/drtmle_composite/replicates.parquet')
    for est in ['ey[high]','ey[low]','ey[mid]','ate[low vs high]']:
        s = r[(r.estimand==est)&(r.implementation.str.startswith(impl))&(r.scenario=='three_arm_mar_outcome_and_treatment')]
        report(s, f'comp {impl} {est}', *((-1,1) if 'ate' in est else (0,1)))
