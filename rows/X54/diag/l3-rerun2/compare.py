# RUN1 and RUN2 are the folders with the unpacked outputs of the two reruns (W0..W7, V0..V7).
import pandas as pd,numpy as np,glob,sys,os
P=sys.argv[1]; old={}
for f in glob.glob('RUN1/W*/*/property-audit-rows.parquet')+glob.glob('RUN2/V*/*/property-audit-rows.parquet'): old.setdefault(f.split('/')[-2],[]).append(f)
out=[]
for f in glob.glob(P+'/*.parquet'):
    k=os.path.basename(f)[:-8]; n=pd.read_parquet(f); N=int(sys.argv[2])
    if k not in old: continue
    o=pd.concat([pd.read_parquet(g,filters=[('replicate','<',N)]) for g in old[k]])
    j=o.merge(n,on=['estimate_cell','replicate'],how='outer',suffixes=('_o',''),indicator=True); j['k']=k; out.append(j)
j=pd.concat(out,ignore_index=True); print(j._merge.value_counts().to_dict())
m=j[j._merge=='both'].copy(); x=m.estimate_cell.str.extract(r'^(?P<fam>ltmle_(?:in_sample|cross_fitted))_(?P<mech>[a-z]+)_(?P<link>[a-z]+)-(?P<design>[^-]+)-(?P<est>.*)__(?P<sizes>[^_]+(?:_step)?)__j(?P<J>\d+)$'); m=m.join(x); m.J=m.J.astype(int)
m['hid']=m.trigger.notna()&m.trigger_o.isna(); m['shown']=m.trigger.isna()&m.trigger_o.notna()
m['de']=(m.estimate-m.estimate_o).abs()/m.std_error_o; m['rse']=m.std_error/m.std_error_o
print('rows',len(m),'newly hidden',m.hid.sum(),'newly shown',m.shown.sum(),'moved>1e-6 SE',(m.de>1e-6).sum(),'>0.01',(m.de>.01).sum(),'>.1',(m.de>.1).sum(),'>1',(m.de>1).sum()); print(m.rse.describe(percentiles=[.001,.01,.5,.99,.999]).to_dict())
print(m[m.hid].trigger.value_counts().to_dict()); pd.set_option('display.width',250)
print(m.groupby('design').agg(n=('hid','size'),hid=('hid','mean'),shown=('shown','mean'),mv=('de',lambda s:(s>1e-6).mean()),big=('de',lambda s:(s>.1).mean()),mx=('de','max'),rmin=('rse','min'),rmax=('rse','max')).round(4).to_string())
print(m[m.hid].groupby(['design','est']).size().unstack(0).fillna(0).astype(int).to_string())
m.to_pickle(P+'.pkl')
