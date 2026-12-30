from screen import S,law,K
import warnings
warnings.simplefilter("ignore")
for name,j in [('k2_l3_none_competing',20),('k3_l2_none_competing',15)]:
 d=law.DESIGNS_BY_NAME[name]
 key=name,'equal40',j
 frame=law.draw(d,j,'equal40',S.draw_seed(*key,0,K.stream_of(key)),latent='scaled')
 original=S.plan
 def plan(design,regimen):
  if regimen.name=='stochastic':
   rule=next(x for x in law.regimens(d) if x.name=='rule')
   return S.DynamicRegimen('stochastic',original(d,rule).plan[:-1]+original(d,regimen).plan[-1:],rule_kind='known')
  return original(design,regimen)
 S.plan=plan
 fit,_=S.fit_draw(d,frame,j,'ltmle_cross_fitted','estimated')
 S.plan=original
 for label in ['always','rule','stochastic']:
  est=fit.estimates[f'ate_regimen[{label} vs never, death @ t={d.nodes-1}]']
  print(j,label,est.psi,est.plugin_std_error,est.estimand_floor,est.inference,est.reference_df,est.floor_reason)
