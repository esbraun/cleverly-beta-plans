import warnings
from splice import S,law,frame_of,E
from cleverly import _support_rows as R, _inference_status as I
from tests.studies import point_survival_properties as P
for row in R.LONGITUDINAL_ROWS:
 if row.key.dependence in ('t','below_floor','replicate','clustered') and R.CLUSTER_COUNTS.get(row.id,0)<40:
  print(row.id,row.key.engine,row.key.family,row.key.treatment,row.key.missing,row.key.dependence)
with warnings.catch_warnings():
 warnings.simplefilter("ignore")
 r=P.fit_label("clustered_t5",P.draw("clustered_t5",2000,42))
 print('held',[(k,x.inference,x.support.label,x.estimand_floor) for k,x in r.estimates.items() if 'arm0 @ t=5]' in k])
for fam,n in [('ltmle_in_sample','k1_l2_none_end'),('ltmle_cross_fitted','k2_l2_censored_end')]:
 d=law.DESIGNS_BY_NAME[n]
 r,_=S.fit_draw(d,frame_of((n,'equal40',39),1),39,fam,'estimated',exclude=('stochastic',))
 print('supported',[(e.name,e.kind) for e in S.estimands(n) if e.name in r.estimates and r.estimates[e.name].support.label=='supported'])
n='k2_l2_none_survival'
d=law.DESIGNS_BY_NAME[n]
base=E.estimand_interval_floor
def amended(*a,**kw):
 f,b,w=base(*a,**kw)
 return (40,I.UNMEASURED_ESTIMAND_STATUS,'pending remeasurement') if f<40 else (f,b,w)
for fun in (base,amended):
 E.estimand_interval_floor=fun
 with warnings.catch_warnings(record=True) as seen:
  warnings.simplefilter("always")
  r=S.subject(d,20,'ltmle_cross_fitted','estimated',exclude=('adverse','rule','stochastic','first')).fit(frame_of((n,'equal40',20),1),id=law.ID,**law.columns(d))
  x=next(iter(r.estimates.values()))
  print(x.name,x.inference,x.support.label,x.estimand_floor,x.floor_reason,x.psi,{k:v for k,v in x.to_dict().items() if k in ('ci_lower','ci_upper','p_value','std_err')})
  print('summary',str(r.summary()).find('pending remeasurement'),'frame',list(r.to_frame().columns),'warnings',[(w.category.__name__,str(w.message)[:75]) for w in seen][:4])
  print('status counts',set(x.inference for x in r.estimates.values()))
  print('warnings',set(w.category.__name__ for w in seen))
  from cleverly.estimators.serialize import loads,dumps
  y=loads(dumps(r)).estimates[x.name]
  print('saved',y.inference,y.floor_reason,y.psi,y.ci)
  try:
   from cleverly.plotting._curves import _read_curve
   points,_=_read_curve(r,'risk',None)
   print('plot intervals',sum(t.lower is not None for t in points),len(points))
  except Exception as error: print(type(error).__name__,str(error)[:100])
