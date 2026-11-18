import numpy as np, pandas as pd
from tests.studies import few_cluster_adaptive_pilot as P
d=pd.read_csv('tests/canonical/few_cluster_adaptive_learners/pilot.csv.gz')
R=4000
for fit in ['glm_in_sample','glm_stacked','tmle_in_sample','tmle_stacked']:
  arm='glm_reference' if 'glm' in fit else 't_reference'
  for law in ['equal10','nonlinear10']:
    for j in [10,20,40]:
      g=d[d.cell==f'{fit}__{law}__j{j}__{arm}']; n=len(g); k=int(g.covered.sum())
      p1=P.lower_end_pass(k,n,R,0.90); ps=P.lower_end_pass(k,n,R,0.92)
      r,se=P.log_variance_ratio(g.estimate,g.std_error); pv=P.normal_pass(r,se,se*np.sqrt(n/R),np.log(0.8649))
      e=(g.estimate-g.truth); b=e.mean()/e.std(); a,c=1/np.sqrt(n),1/np.sqrt(R)
      pg2=P.normal_pass(-abs(b),a,c,-0.25)-(1-P.normal_pass(abs(b),a,c,-0.25))
      print(f'{fit:15s} {law:11s} j{j:<3d} n={n} cov={k/n:.3f} pG1={p1:.2f} pShown={ps:.2f} pVR={pv:.2f} pG2={pg2:.2f} prod={p1*ps*pv*pg2:.3f}')
