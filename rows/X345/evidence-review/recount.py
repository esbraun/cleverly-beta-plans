import warnings,numpy as np,pandas as pd
warnings.filterwarnings("ignore")
from dataclasses import replace
from tests.studies import sdr_repeated_properties as S
from tests.studies.evidence.schema import reported_inference
from cleverly._inference_status import CONSTANT_NODE_STATUS
from cleverly.exceptions import CapabilityError
for spec in S.FIT_SETS:
 family,arm,n=spec
 if not (family=="correction_necessity" or (family,arm) in [("double_robustness","both_wrong"),("small_sample_calibration","in_sample")]):continue
 table=pd.read_parquet(S.STUDY.artifacts/"property-replicates.parquet",filters=[("property","=",family)])
 hits=0
 over=[]
 bad=0
 for (p,) in S._payloads((spec,)):
  f=S._draw(p)
  mask=f.A1==1
  active=[]
  for t in (2,3):
   a,y=f[f"A{t}"],f[f"Y{t}"]
   mask=mask&(a==(f[f"Y{t-1}"]>0))&y.notna()
   for j in [0,1]:
    z=mask&(a==j)
    if y[z].nunique()==1:active.append((t,z.to_numpy(),(mask&~z).to_numpy()))
  if not active:continue
  hits+=1
  r=S.fit(f,"mechanism_correct" if family=="correction_necessity" else arm)
  for t,z,other in active:
   fit=next(v for v in r.fits.values() if v.horizon==t and v.regimen.label==S.RULE_LABEL)
   step=next(v for v in fit.steps if v.time==t)
   assert np.array_equal(z|other,step.clever!=0)
   v=min(3/z.sum(),np.mean((step.pseudo_outcome[other]-step.targeted[other])**2))
   d=v*sum(step.clever[z]**2)/len(f)**2
   if t!=3:continue
   for label in ["rule_t3","rule_vs_never_t3"]:
    e=r[S.label_estimand(label)]
    s=d/(d+e.variance)
    if s<=.1:continue
    over.append((p[2],label,round(float(s),5)))
    if family!="correction_necessity":continue
    x=replace(e,inference=CONSTANT_NODE_STATUS)
    try:x.std_error
    except CapabilityError:bad+=1
    pair=table[(table.replicate==p[2])&table.cell.str.startswith(label+"__")]
    print(p[2],p[4],len(pair),e.std_error,reported_inference(x)[0],max(abs(pair.std_error-reported_inference(x)[0])))
 print(spec,hits,len(over),len(set(x[0] for x in over)),bad,over[:5],flush=True)
