import pandas as pd, numpy as np
from scipy import stats
d=pd.read_csv('/home/user/cleverly-tmle/tests/canonical/continuous_survival_variance/variance-rows.csv.gz')
d=d[d.scenario!='v2_heavy_weights'].copy()
d['S']=np.where(d.variance_rel_sd>0.125,np.maximum(d.ic_std_error,d.pv_std_error),d.ic_std_error)
z=stats.norm.ppf(.975)
d['q']=stats.t.ppf(.975,np.maximum(2/np.maximum(d.variance_rel_sd.values,1e-6)**2,5))/z
y=d.estimate.values; t=d.truth.values; s=d.S.values; lev=d.level.values.astype(bool)
yy=np.clip(y,1e-6,1-1e-6); tt=np.clip(t,1e-6,1-1e-6)
# standardized distance on inference scale
dist=np.where(lev, np.abs(np.log(yy/(1-yy))-np.log(tt/(1-tt)))/(s/(yy*(1-yy))), np.abs(y-t)/s)/z
d['dist']=dist
fq=d.first_quartile.values.astype(bool)
print('t mean q/z all',d.q.mean().round(4),'FQ',d.q[fq].mean().round(4),'later',d.q[~fq].mean().round(4))
d['row']=d.scenario+'|'+d.estimand+'|'+d.first_quartile.astype(str)
def E(cov_ind, mask):
    g=pd.Series(cov_ind[mask]).groupby(d.row.values[mask]).mean()
    return np.mean(np.abs(g-.95)), g
for f in np.arange(1.00,1.121,0.01):
    print(f'global {f:.2f}: FQ E {E(d.dist.values<=f,fq)[0]:.4f} later E {E(d.dist.values<=f,~fq)[0]:.4f} all E {E(d.dist.values<=f,np.ones_like(fq))[0]:.4f}')
ct=d.dist.values<=d.q.values
print('t: FQ E %.4f later %.4f all %.4f'%(E(ct,fq)[0],E(ct,~fq)[0],E(ct,np.ones_like(fq))[0]))
# shuffled nu placebo: permute q across all fits within the gated family
rng=np.random.default_rng(1)
for k in range(3):
    qp=rng.permutation(d.q.values)
    cp=d.dist.values<=qp
    print('shuffled-q placebo: FQ E %.4f later %.4f'%(E(cp,fq)[0],E(cp,~fq)[0]))
# per-time factor placebo: t's mean q at FQ for FQ rows, t's mean later for later rows
fqf=d.q[fq].mean(); lf=d.q[~fq].mean()
cpt=d.dist.values<=np.where(fq,fqf,lf)
print('time-indexed factor (%.3f FQ, %.3f later): FQ E %.4f later %.4f'%(fqf,lf,E(cpt,fq)[0],E(cpt,~fq)[0]))
d.to_parquet('d.parquet')
