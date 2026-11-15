import pandas as pd, numpy as np
from scipy.stats import beta
d=pd.read_csv('tests/canonical/few_cluster_adaptive_learners/pilot.csv.gz')
def cp(k,n,a=0.01): return (beta.ppf(a/2,k,n-k+1) if k>0 else 0, beta.ppf(1-a/2,k+1,n-k) if k<n else 1)
# controls identical?
for law in ['equal10','nonlinear10']:
  for j in [10,20,40]:
    a=d[d.cell==f'interpolating_control__{law}__j{j}__interpolating_control'].set_index('replicate')
    b=d[d.cell==f'stacked_control__{law}__j{j}__stacked_control'].set_index('replicate')
    print(law,j,'max|dpsi|',np.abs(a.estimate-b.estimate).max(),'max|dse|',np.abs(a.std_error-b.std_error).max(),'cov',a.covered.mean(), 'se/sd',a.std_error.mean()/a.estimate.std(), 'bias/sd', (a.estimate-a.truth).mean()/a.estimate.std())
print()
for fit in ['tmle_in_sample','tmle_stacked','glm_in_sample','glm_stacked']:
  arm='glm_reference' if 'glm' in fit else 't_reference'
  tot=[0,0]
  for law in ['equal10','nonlinear10']:
    for j in [10,20,40]:
      g=d[d.cell==f'{fit}__{law}__j{j}__{arm}']
      k=int(g.covered.sum()); n=len(g); tot[0]+=k; tot[1]+=n
      vr=(g.std_error**2).mean()/g.estimate.var(ddof=1)
      print(fit,law,j,f'{k}/{n}',f'cov={k/n:.3f}',f'VR={vr:.2f}', f'bias/sd={(g.estimate-g.truth).mean()/g.estimate.std():.2f}', f'med se/sd={g.std_error.median()/g.estimate.std():.2f}', 'sl1',round(g.sl_single.mean(),2))
  print(fit,'pooled',tot, round(tot[0]/tot[1],3), [round(x,3) for x in cp(*tot)])
g=d[d.cell=='ltmle_crossfit__equal40__j20__t_reference']; print('ltmle',g.covered.sum(),len(g),(g.std_error**2).mean()/g.estimate.var())
