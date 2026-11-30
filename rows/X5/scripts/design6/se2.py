import numpy as np
from pathlib import Path
from tests.studies import mediation_static_pilot as p, mediation_static as study, _mediation_static_law as law
recs=[r for r in p.read_raw([Path('/home/user/x5-pilot/calibration')]).values() if r['law']=='S' and r['replicate']<16000]
tr=study.truths('S')
for lab in ('theta10','iie','iie_rr','ite'):
    est=np.array([r['fits']['truth']['readings'][lab][0] for r in recs]); se=np.array([r['fits']['truth']['readings'][lab][1] for r in recs]); t=tr[lab]
    if lab in law.RATIOS: est,t=np.log(est),np.log(t)
    err=est-t; rms=np.sqrt((se**2).mean())
    c_const=np.mean(np.abs(err)<=1.96*rms); c_mean=np.mean(np.abs(err)<=1.96*se.mean())
    lo=se<np.quantile(se,0.5)
    print(lab, 'corr(|err|,se)=%.3f'%np.corrcoef(np.abs(err),se)[0,1], 'cov(own SE)=%.4f cov(const RMS SE)=%.4f cov(const mean SE)=%.4f'%(np.mean(np.abs(err)<=1.96*se),c_const,c_mean),
          'cov low-SE half=%.4f high half=%.4f'%(np.mean(np.abs(err[lo])<=1.96*se[lo]),np.mean(np.abs(err[~lo])<=1.96*se[~lo])),
          'SE quantiles/eff', np.round(np.quantile(se,[.05,.5,.95,.999])/study.efficient_sd('S_'+lab),3))
