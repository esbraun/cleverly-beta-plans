import pandas as pd,glob,pyarrow.parquet as pq
R='/home/user/x337-head/tests/canonical/few_cluster_longitudinal_msm/'
L=lambda d: pd.concat([pd.read_parquet(f) for f in glob.glob(f'/tmp/x337p/{d}/*.parquet')])
b,h=L('msmb'),L('msm'); k=['cell','replicate']
a=pd.concat([x.to_pandas() for x in pq.ParquetFile(R+'property-audit-rows.parquet').iter_batches(columns=['estimate_cell','replicate','estimate','std_error'],batch_size=500000)]); a=a[a.replicate<10]; a['cell']=a.estimate_cell.astype(str)+'__t_reference'
c=b.merge(a,on=k,suffixes=('','_c')); print('base v committed: matched',len(c),'estimate differs',((c.estimate-c.estimate_c).abs()>1e-12).sum(),'max',(c.estimate-c.estimate_c).abs().max(),'| se differs',((c.std_error-c.std_error_c).abs()>1e-12).sum())
m=b.merge(h,on=k,how='outer',suffixes=('','_h'),indicator=True); print(m._merge.value_counts().to_dict()); keys=set(map(tuple,b[k].values)) and None
m=m[m._merge=='both'].copy(); print(m.cell.iloc[0],m.kind.unique()[:6])
m['design']=m.cell.str.extract(r'-(k\d_l\w_\w+?_(?:end|survival|competing))-')[0]; m['j']=m.cell.str.extract(r'__j(\d+)__')[0].astype(int)
m['family']=m.cell.str.extract(r'^(ltmle_(?:in_sample|cross_fitted))')[0]
m['d']=(m.estimate_h-m.estimate).abs(); m['z']=m.d/m.std_error; m['mv']=m.d>1e-12; m['flip']=m.covered!=m.covered_h; m['wd']=m.withheld.astype(str)!=m.withheld_h.astype(str); m['r']=m.std_error_h/m.std_error
print('pairs',len(m),'moved',m.mv.sum(),'maxd',m.d.max(),'maxz',m.z.max(),'flips',m.flip.sum(),'withheld',m.wd.sum())
f=pd.read_csv(R+'point-floors.csv')[['family','design','kind','floor']]
q=m.merge(f,on=['family','design','kind'],how='left'); print('no floor',q.floor.isna().mean())
q=q[q.j>=q.floor]; print('at/above floor',len(q),'moved',q.mv.sum(),'maxd',q.d.max(),'maxz',q.z.max(),'flips',q.flip.sum(),'net',(q.covered_h.astype(float)-q.covered.astype(float)).sum(),'wd',q.wd.sum(),'se ratio',q.r.min(),q.r.max())
c=m[m.design.str.contains('_lc_')]; print('continuous',len(c),'moved',c.mv.sum(),'maxd',c.d.max(),'maxz',c.z.max(),'flips',c.flip.sum(),'wd',c.wd.sum(),'se ratio',c.r.min(),c.r.max(),sorted(c.j.unique()))
