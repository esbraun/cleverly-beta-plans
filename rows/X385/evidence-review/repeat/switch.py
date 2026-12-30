import runpy
import numpy as np,pandas as pd
from tests.studies import few_cluster_moments as fm,few_cluster_sequential as seq
arms=(fm.POSITIVE_ARM,fm.CONTROL_ARM)
import random
h=random.Random(385)
for m0 in (.79,.795):
 a0=[h.uniform(m0-.08,m0+.08) for i in range(7889)]+[1.6]+[.55]*70
 data=pd.DataFrame(dict(cell="a",estimate=np.tile([-1.,1.],3980),truth=0.,replicate=np.arange(7960)))
 for arm in arms:
  for key,val in zip(fm.ARM_FIELDS,[1. if arm==arms[0] else a0,0,1,0,2.]):
   data[key+'__'+arm]=val
 def read():
  return fm.moments(data,arms=arms,audit=8000).iloc[0].to_dict()
 base=read()
 for arm in arms:
  data.loc[7889:,"withheld__"+arm]=1
  data.loc[7889:,"covered__"+arm]=0
 after=read()
 for row in [base,dict(after,sitmax=1.6),after]:
  print(m0,seq.decide(row,look=8000,lost=40,licensed=True).decision,round(seq.imputed_bounds(row,8000,40,2.584,seq.COMPONENTS)['C1'],6))

