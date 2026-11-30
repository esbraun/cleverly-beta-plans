import numpy as np, pandas as pd
from pathlib import Path
from tests.studies import mediation_static_pilot as p, mediation_static as study, _mediation_static_law as law
raw=[Path('/home/user/x5-pilot/calibration')]
recs=[r for r in p.read_raw(raw).values() if r['mode']=='calpilot']
for name in ('S','S0'):
    mine=sorted([r for r in recs if r['law']==name],key=lambda r:r['replicate'])
    mine=[r for r in mine if r['replicate']<16000]
    print(name,len(mine))
    tr=study.truths(name)
    for lab in mine[0]['fits']['truth']['readings']:
        est=np.array([r['fits']['truth']['readings'][lab][0] for r in mine]); se=np.array([r['fits']['truth']['readings'][lab][1] for r in mine])
        t=tr[lab]
        if lab in law.RATIOS: est=np.log(est); t=np.log(t)
        key=f'{name}_{lab}'
        eff=study.efficient_sd(key) if key in study.EFFICIENCY_BOUNDS else np.nan
        sd=est.std(ddof=1)
        z=(est-t)/se
        cov=np.mean(np.abs(z)<=1.959964)
        # bootstrap SD of sd/eff
        rng=np.random.default_rng(0); bs=[]
        for b in range(500):
            i=rng.integers(0,len(est),len(est)); bs.append(est[i].std(ddof=1))
        bsd=np.std(bs)/eff
        k=((est-est.mean())**4).mean()/est.var()**2
        print(f"{lab:8s} sd/eff={sd/eff:.4f}(+-{bsd:.4f}) meanSE/eff={se.mean()/eff:.4f} rmsSE/eff={np.sqrt((se**2).mean())/eff:.4f} meanSE/sd={se.mean()/sd:.4f} rms/sd={np.sqrt((se**2).mean())/sd:.4f} cov={cov:.4f} bias/sd={(est.mean()-t)/sd:+.4f} kurt={k:.1f} sd(z)={z.std():.4f} cvSE={se.std()/se.mean():.3f}")
