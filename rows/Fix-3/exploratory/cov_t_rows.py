import pandas as pd, numpy as np
from scipy import stats
def cov(d, c, dfs):
    r = pd.read_parquet(f'tests/canonical/{d}/property-replicates.parquet')
    s = r[r.cell==c]; s = s[np.isfinite(s.estimate)&np.isfinite(s.std_error)]
    T = np.abs((s.estimate-s.truth)/s.std_error).values
    out = {}
    for df in dfs:
        q = 1.959964 if df is None else stats.t.ppf(.975, df)
        out[df] = round(float(np.mean(T<=q)),4)
    # logit-scale for bounded means
    return out
print('v2_ey1', cov('tmle3_stratified','v2_ey1__correctly_specified',[None,100,50,30,17,10]))
print('v2_ate', cov('tmle3_stratified','v2_ate__correctly_specified',[None,100,69,50,30]))
print('drt v2_ate', cov('drtmle_stratified','v2_ate__correctly_specified',[None,100,50,30,15]))
print('id v2_a', cov('tmle3_stratified_msm','identity_v2_a__correctly_specified',[None,100,50,30]))
print('logit v2_a', cov('npcausal_stratified_incremental','logit_v2_a__correctly_specified',[None,100,50,30]))
print('comp ate', cov('drtmle_composite','ate__correctly_specified',[None,100,50,30]))
print('mar ate', cov('drtmle_mar_multi_arm','ate__correctly_specified',[None,100,50,30]))
# logit transform interval for v2_ey1
r = pd.read_parquet('tests/canonical/tmle3_stratified/property-replicates.parquet')
s = r[r.cell=='v2_ey1__correctly_specified']
e,se,t = s.estimate.values, s.std_error.values, s.truth.values
le = np.log(e/(1-e)); lse = se/(e*(1-e)); lt = np.log(t/(1-t))
for df in [None, 50, 17]:
    q = 1.959964 if df is None else stats.t.ppf(.975, df)
    c = np.abs(le-lt)/lse <= q
    lo = np.mean((le - q*lse) > lt); hi = np.mean((le+q*lse) < lt)
    print('logit v2_ey1 df',df, c.mean().round(4), 'miss low-side(truth below)',lo.round(4),'miss high',hi.round(4))
for df in [None, 17]:
    q = 1.959964 if df is None else stats.t.ppf(.975, df)
    print('identity v2_ey1 df',df,'truth below lower', np.mean(e-q*se>t).round(4),'truth above upper', np.mean(e+q*se<t).round(4))
