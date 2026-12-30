import pandas as pd,numpy as np,json
P='/tmp/x337p/fc/'
c=['cell','replicate','estimate','std_error','covered','withheld','kind']
b,h=(pd.read_parquet(P+t+'.parquet')[c] for t in('base','head'))
b,h=(x[x.cell.str.endswith('__t_reference')] for x in(b,h))
m=b.merge(h,on=['cell','replicate'],how='outer',suffixes=('','_h'),indicator=True); print(m._merge.value_counts().to_dict())
m=m[m._merge=='both'].copy()
s=m.cell.str.extract(r'^(?P<fit>\w+)-(?P<design>k\d_l\w_\w+?_(?:end|survival|competing))-(?P<est>.*?)__(?P<sizes>\w+?40)__j(?P<j>\d+)__'); m=pd.concat([m,s],axis=1); m['j']=m.j.astype(int)
m['d']=(m.estimate_h-m.estimate).abs(); m['z']=m.d/m.std_error; m['mv']=~((m.d<=1e-12)|(m.estimate.isna()&m.estimate_h.isna())); m['flip']=m.covered!=m.covered_h; m['wd']=m.withheld!=m.withheld_h
m['r']=m.std_error_h/m.std_error
print('rows',len(m),'moved',m.mv.sum(),m.mv.mean(),'max d',m.d.max(),'max z',m.z.max(),'flips',m.flip.sum(),'withheld changes',m.wd.sum())
g=lambda k: m.groupby(k,observed=True).agg(rows=('mv','size'),moved=('mv','mean'),maxd=('d','max'),maxz=('z','max'),z01=('z',lambda x:(x>.01).mean()),flips=('flip','sum'),wd=('wd','sum'),r=('r','mean'))
pd.set_option('display.width',200); print(g('design').to_string()); print(g('j').to_string()); print(g('fit').to_string()); print(g('kind').to_string())
m.drop(columns='_merge').to_parquet(P+'pairs.parquet')
