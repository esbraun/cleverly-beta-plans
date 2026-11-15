import numpy as np, pandas as pd
from scipy.stats import norm
from tests.studies import few_cluster_adaptive_pilot as P
d=pd.read_csv('tests/canonical/few_cluster_adaptive_learners/pilot.csv.gz')
R=4000; z=norm.ppf(.995); fam=1
for fit in ['tmle_in_sample','tmle_stacked','ltmle_crossfit']:
  laws=['equal40'] if fit=='ltmle_crossfit' else ['equal10','nonlinear10']
  for law in laws:
    for j in ([20] if fit=='ltmle_crossfit' else [10,20,40]):
      g=d[d.cell==f'{fit}__{law}__j{j}__t_reference']; n=len(g)
      r,se=P.log_variance_ratio(g.estimate,g.std_error); seR=se*np.sqrt(n/R)
      pvr=norm.cdf((-np.log(0.8649)-z*seR)/seR)
      line=f'{fit:15s} {law:11s} j{j:<3d} seR(logVR)={seR:.4f} P(VR pass|VR=1)={pvr:.3f}'
      p=pvr
      if law=='equal10':
        gl=d[d.cell==f"{'glm_in_sample' if fit=='tmle_in_sample' else 'glm_stacked'}__{law}__j{j}__glm_reference"]
        m=g.merge(gl,on='replicate',suffixes=('','_g')); disc=((m.covered>0)!=(m.covered_g>0)).mean()
        sd=np.sqrt(disc/R); pni=norm.cdf((0.02-z*sd)/sd)
        line+=f' discord={disc:.3f} P(NI|diff=0)={pni:.3f}'; p*=pni
      fam*=p; print(line)
print('family product at target (VR and NI clauses only):',round(fam,3))
