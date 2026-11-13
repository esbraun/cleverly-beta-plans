import numpy as np, pandas as pd
rng=np.random.default_rng(1)
def boot(err, se, B=4000):
    n=len(err); out=[]
    for _ in range(B):
        i=rng.integers(0,n,n); out.append([se[i].mean()/err[i].std(ddof=1), np.sqrt((se[i]**2).mean())/err[i].std(ddof=1)])
    out=np.array(out); return np.quantile(out,[0.005,0.995],axis=0)
def go(df,label):
    err=(df.estimate-df.truth).to_numpy(); se=df.std_error.to_numpy()
    sr=se.mean()/err.std(ddof=1); vr=np.sqrt((se**2).mean())/err.std(ddof=1)
    q=boot(err,se)
    print(f"{label}: SEratio {sr:.4f} [{q[0,0]:.4f},{q[1,0]:.4f}]  RMS-SE ratio {vr:.4f} [{q[0,1]:.4f},{q[1,1]:.4f}]  median-SE/SD {np.median(se)/err.std(ddof=1):.4f}")
r=pd.read_parquet('tests/canonical/mtp_pricing/replicates.parquet'); r=r[r.implementation=='cleverly-mtp-pricing']
for sc in ['pricing_ltmle_tau5','pricing_sdr_tau5']:
    for est in ['ey_regimen[price_down]','ate_regimen[price_down vs natural_prices]','ey_regimen[price_up]']:
        go(r[(r.scenario==sc)&(r.estimand==est)], f"{sc} {est}")
p=pd.read_parquet('tests/canonical/mtp_boundaries/property-replicates.parquet')
for cell in ['p4_sdr__correctly_specified','p4__correctly_specified']:
    go(p[p.cell==cell], cell)
b=pd.read_parquet('tests/canonical/mtp_boundaries/replicates.parquet'); b=b[b.implementation!='lmtp']
for sc in ['boundaries_ltmle','boundaries_sdr']:
    for est in ['ey_regimen[p4]','ate_regimen[p4 vs natural]']:
        go(b[(b.scenario==sc)&(b.estimand==est)], f"{sc} {est}")
