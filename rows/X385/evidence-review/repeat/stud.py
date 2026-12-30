from tests.studies import sdr_repeated_properties as sr
import numpy as np, warnings
warnings.simplefilter("ignore")
print(sr.GATED_LABELS,sr.RULE_LABEL)
spec=next(x for x in sr.FIT_SETS if x[0]=='correction_necessity')
counts=np.zeros(5,int)
for (p,) in sr._payloads((spec,)):
 f=sr._draw(p); k=f.A1==1; flags=[]
 for t in (2,3):
  k &= (f[f'A{t}']==(f[f'Y{t-1}']>0)) & f[f'Y{t}'].notna()
  for j in range(2,t+1):
   flags.append(any(f[f"Y{t}"][k&(f[f"A{j}"]==a)].nunique()==1 for a in [0,1]))
 counts+=flags+[any(flags),any(flags[1:])]
 if not any(flags):continue
 r=sr.fit(f,"mechanism_correct")
 for x in r.fits.values():
  if x.regimen.label==sr.RULE_LABEL and x.horizon==3:
   assert np.array_equal(x.steps[-1].clever!=0,k)
print(counts)
