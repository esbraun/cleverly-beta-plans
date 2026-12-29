import numpy as np,pandas as pd
from scipy.special import expit
from tests.studies import outcome_floor_targeting as o,small_sample_laws as s,small_sample_wald_properties as w,asymmetric_wald_properties as a
for k,c in o.CELLS.items():
 l=c.law
 if not isinstance(l,o.laws.PointArms):continue
 for arm in (0,1):
  p=o.laws.clipped_mean(lambda x:expit(x if arm else -x)*l._risk(arm,x))
  prob=(1-p)**c.n+(.5+p)**c.n-2*.5**c.n
  print(k,arm,prob,prob*c.kept)
 if k.startswith("near"):
  hits=[]
  for i in range(c.kept):
   f=l.draw(c.n,o.sample_rng(k,i))
   if f.y[f.a==0].nunique()==1:hits.append(i)
  print(k,hits)
for study in [w,a]:
 for c in study.study.GROUPS:
  probs=[s.constant_cell_share(c.law,c.n,"ey[%d]"%j) for j in range(2)]
  if np.isnan(probs).any():continue
  hits=[[],[]]
  if max(probs)*c.replicates>1e-6 or c.law=="h2":
   for i in range(c.replicates):
    f=study._draw(c.label,i)
    x={k.lower():f[k].to_numpy() for k in f}
    keep=x['v']==2 if 'v' in x else True
    for arm in range(2):
     y=x["y"][keep&(x["a"]==arm)]
     if len(y) and not np.ptp(y):hits[arm].append(i)
  print(study.STUDY.slug,c.label,c.replicates,np.array(probs)*c.replicates,[len(z) for z in hits],[z[:3] for z in hits])
