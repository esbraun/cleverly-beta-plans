import numpy as np, pandas as pd
from scipy.stats import skew, kurtosis
def describe(df, label):
    err = df.estimate - df.truth
    se = df.std_error
    t = err/se
    q = pd.qcut(se, 4, labels=False)
    cov_q = [df.covered[q==k].mean() for k in range(4)]
    lo = (t > 1.96).mean(); hi = (t < -1.96).mean()
    print(f"{label}: R={len(df)} cov={df.covered.mean():.4f} SEratio={se.mean()/err.std(ddof=1):.4f} "
          f"corr(err,se)={np.corrcoef(err,se)[0,1]:.3f} miss_hi(est>truth)={lo:.4f} miss_lo={hi:.4f} "
          f"covByQ={[round(c,3) for c in cov_q]} skew(est)={skew(err):.2f} exkurt(est)={kurtosis(err):.2f} "
          f"cv(se)={se.std()/se.mean():.3f} skew(se)={skew(se):.2f}")
r=pd.read_parquet('tests/canonical/mtp_pricing/replicates.parquet')
r=r[r.implementation=='cleverly-mtp-pricing']
for sc in ['pricing_ltmle_tau5','pricing_sdr_tau5','pricing_ltmle_tau3']:
    for est in ['ey_regimen[price_down]','ate_regimen[price_down vs natural_prices]','ey_regimen[price_up]']:
        describe(r[(r.scenario==sc)&(r.estimand==est)], f"{sc} {est}")
p=pd.read_parquet('tests/canonical/mtp_boundaries/property-replicates.parquet')
for cell in ['p4_sdr__correctly_specified','p4__correctly_specified']:
    d=p[(p.cell==cell)]
    print(cell, d.n.unique())
    describe(d, cell)
b=pd.read_parquet('tests/canonical/mtp_boundaries/replicates.parquet')
b=b[b.implementation!='lmtp']
for sc in ['boundaries_ltmle','boundaries_sdr']:
    for est in ['ey_regimen[p4]','ate_regimen[p4 vs natural]']:
        describe(b[(b.scenario==sc)&(b.estimand==est)], f"{sc} {est}")
