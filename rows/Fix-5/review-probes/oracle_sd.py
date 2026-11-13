import numpy as np, pandas as pd
def go(df,label):
    err=(df.estimate-df.truth).to_numpy(); se=df.std_error.to_numpy(); sd=err.std(ddof=1)
    cov=(np.abs(err)<=1.96*se).mean(); covo=(np.abs(err)<=1.96*sd).mean()
    rms=np.sqrt((se**2).mean())
    covr=(np.abs(err)<=1.96*rms).mean()
    print(f"{label}: R={len(err)} wald {cov:.3f} fixed-SD(empirical) {covo:.3f} fixed-RMS-SE {covr:.3f} above {(err>1.96*sd).mean():.3f} below {(err<-1.96*sd).mean():.3f}")
r=pd.read_parquet('tests/canonical/mtp_pricing/replicates.parquet'); r=r[r.implementation=='cleverly-mtp-pricing']
for sc in ['pricing_ltmle_tau5','pricing_sdr_tau5']:
    for est in ['ey_regimen[price_down]','ate_regimen[price_down vs natural_prices]']:
        go(r[(r.scenario==sc)&(r.estimand==est)], f"{sc} {est}")
p=pd.read_parquet('tests/canonical/mtp_boundaries/property-replicates.parquet')
for cell in ['p4_sdr__correctly_specified','p4__correctly_specified']:
    go(p[p.cell==cell], cell)
