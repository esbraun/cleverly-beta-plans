import runpy
exec(open('scratch/policy.py').read().split("for order")[0].replace("np.where(a,0.,g.normal(size=n))","np.where(a,0.,g.binomial(1,.3,n))").replace("LinearRegression(),treatment","LogisticRegression(),treatment").replace(",q_bounds=(-10,10)",""))
from tests.studies import few_cluster_moments as fm,few_cluster_sequential as seq
arms=(fm.POSITIVE_ARM,fm.CONTROL_ARM)
import random
h=random.Random(385)
for m0 in (.79,.795):
 a0=[h.uniform(m0-.08,m0+.08) for i in range(7950)]+[1.6]*10
 data=pd.DataFrame(dict(cell="a",estimate=np.tile([-1.,1.],3980),truth=0.,replicate=np.arange(7960)))
 for arm in arms:
  for key,val in zip(fm.ARM_FIELDS,[1. if arm==arms[0] else a0,0,1,0,2.]):
   data[key+'__'+arm]=val
 def read():
  return fm.moments(data,arms=arms,audit=8000).iloc[0].to_dict()
 base=read()
 for arm in arms:
  data.loc[7950:,"withheld__"+arm]=1
  data.loc[7950:,"covered__"+arm]=0
 after=read()
 for row in [base,dict(after,sitmax=1.6),after]:
  print(m0,seq.decide(row,look=8000,lost=40,licensed=True).decision,round(seq.imputed_bounds(row,8000,40,2.584,seq.COMPONENTS)['C1'],6))
from tests.studies import sdr_repeated_properties as sr
from dataclasses import replace
from tests.studies.evidence.schema import reported_inference
spec=next(x for x in sr.FIT_SETS if x[0]=='correction_necessity')
counts=[0,0,0]
for (p,) in sr._payloads((spec,)):
 f=sr._draw(p); keep=(f.A1==1)
 for t in (2,3):
  keep &= (f[f'A{t}']==(f[f'Y{t-1}']>0)) & f[f'Y{t}'].notna()
 if not any(keep[f.A3==j].sum() and f.Y3[keep&(f.A3==j)].nunique()==1 for j in (0,1)): continue
 counts[0]+=1
 r=sr.fit(f,"mechanism_correct")
 for k,e in r.estimates.items():
  if sr.RULE_LABEL in k and 't=3' in k:
   w=replace(e,inference="constant_node_plugin")
   counts[1]+=reported_inference(w)==reported_inference(e)
   try: w.std_error
   except Exception: counts[2]+=1
print(counts)
