from tests.studies import few_cluster_longitudinal_designs as D
import cleverly._inference_status as S
import numpy as np
name="k3_l3_none_survival"; d=D.law.DESIGNS_BY_NAME[name]
old=S.LONGITUDINAL_ESTIMAND_FLOORS
key=("ltmle_cross_fitted",S.PanelDesign(3,3,"none","survival"),"rule_mean")
print(old[key],flush=True)
for i in range(5):
 f=D.law.draw(d,39,"equal40",D.draw_seed(name,"equal40",39,i,"property"),latent="scaled")
 def fit(floor):
  S.LONGITUDINAL_ESTIMAND_FLOORS={**old,key:floor}
  r,_=D.fit_draw(d,f,39,key[0],"estimated")
  x=next(x for x in r.fits.values() if x.horizon==3 and x.regimen.label=="rule")
  m=x.steps[-1].clever!=0
  flat=any(f.Y3[m&(f[k]==v)].nunique()==1 for k in ["A2","A3"] for v in (0,2))
  e=r.estimates["risk_regimen[rule @ t=3]"]
  return flat,e.inference,e.supplies_inference,e.plugin_interval,e.floor_reason
 a=fit(30);b=fit(40)
 print(i,*a[:3],b[1],b[2],a[3]==b[3],a[4],flush=True)
