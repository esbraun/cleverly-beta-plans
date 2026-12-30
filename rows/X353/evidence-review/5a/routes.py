from screen import S,K,pd,D,np
from tests.studies import few_cluster_floor as f
for reds in ([11],[11,20],[20,30],[39]):
 cells={}
 for j in S.LADDERS['ltmle_cross_fitted']:
  for fit in ('x','y'):
   good=j not in reds or fit=='y'
   c=fit+str(j)
   cells[fit,'law','e',j]=dict(cell=c,passed=True),dict(cell=c+'c',passed=good,paired_se_ratio_ci_upper=.6,paired_positive_se_ratio_ci_upper=1.1 if good else 1.21)
 print(reds,f.kind_floor(cells,family='a',kind='b',anchor=5,contrast_floor=5,ladder=S.LADDERS['ltmle_cross_fitted'],owner='o',prefix='p').floor)
for file in ['ref','former']:
 t=pd.read_parquet('../scratch/'+file+'.parquet')
 t['e']=t.estimate_cell.str.split('-').str[2].str.split('__').str[0]
 x=t[t.e.str.contains('t=1') & t.e.str.contains('always vs never|rule vs never')].copy()
 print(x.e.unique()[:6],x.package_kind.unique())
 x['code']=x.e.str.replace('always','rule')
 for (name,g) in x.groupby('code'):
  a=g.pivot(index='replicate',columns='kind',values='estimate')
  b=g.pivot(index='replicate',columns='kind',values='std_error')
  print(file,name,len(a.dropna()),a.diff(axis=1).abs().max().max(),b.diff(axis=1).abs().max().max())
print('at floor')
a,b=[pd.read_parquet('../scratch/'+i+'.parquet').sort_values(['estimate_cell','replicate']).reset_index(drop=True) for i in ['ref','former']]
q=(a.kind=='stochastic_mean')
print(q.sum(),(a.estimate[q]-b.estimate[q]).abs().max(),(a.std_error[q]-b.std_error[q]).abs().max())
c=pd.read_csv(D/'property-not-decided.csv')
c=c[c.cell.str.startswith('ltmle_cross_fitted_known-k2_l3_none_competing-')&c.cell.str.endswith('__equal40__j7')]
print('red cover',len(c),c.red_clusters.min())
from screen import law,dataclasses
from tests.studies import few_cluster_longitudinal_record as R
name='k2_l3_none_competing'
for j in (16,20):
 key=name,'equal40',j
 d=law.DESIGNS_BY_NAME[name]
 frame=law.draw(d,j,'equal40',S.draw_seed(*key,0,K.stream_of(key)),latent='scaled')
 fit,_=S.fit_draw(d,frame,j,'ltmle_cross_fitted','known')
 for label in ['always','rule']:
  est=fit.estimates[f'ate_regimen[{label} vs never, death @ t=1]']
  print(j,label,est.psi,est.plugin_std_error,est.estimand_floor,est.inference,est.reference_df)
spec=dataclasses.replace(S.S_L2,designs=(name,))
def sub(file,col):
 return pd.concat([x[x[col].str.contains(name)].copy() for x in pd.read_csv(D/file,chunksize=5000,low_memory=False)],ignore_index=True)
table=sub('pilot-gates.csv.gz','design')
study=K.study_cells(spec,table)
import pyarrow.parquet as pq
alllooks=pd.concat([a[a.cell.str.contains(name)].copy() for batch in pq.ParquetFile(D/'property-looks.parquet').iter_batches(10000) for a in [batch.to_pandas()]])
left=K.left_by_run(study,alllooks)
print('release',len(left),'of which selected',sum(s.startswith('ltmle_cross_fitted_known-') and s.endswith('__equal40__j7') for s in left))
gate=K.resolution_gates(K.gates_of(table,spec),left)
print('holding',sum(not gate(s).deferred for s in study.estimate_cell))
r=R.routes(sub('properties.csv','cell'),spec,table,sub('property-not-decided.csv','cell').cell)
print('routes',len(r),'mismatches',sum(r[z.family,name,z.kind].floor!=z.floor for z in sub('point-floors.csv','design').itertuples()))
