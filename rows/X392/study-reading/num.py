import pandas as pd,numpy as np,sys
for nm,p in(('old','/tmp/oldrec'),('new','/home/user/cleverly-tmle/tests/canonical/few_cluster_point_estimands')):
  s=pd.read_csv(p+'/properties.csv',low_memory=False)
  s=s[s.property=='few_cluster_reference'];g=s[s.role.isin(['positive','control'])]
  ps=g[g.role=='positive']
  print(nm,'gated',len(g),'red',(~g.passed.astype(bool)).sum(),'redpos',(~ps.passed.astype(bool)).sum(),len(ps))
  f=pd.read_csv(p+'/property-failures.csv',low_memory=False);print('lost',len(f),f['class'].value_counts().to_dict(),f.message.str[:60].value_counts().head(12).to_dict())
  a=pd.read_csv(p+'/property-failure-accounting.csv',low_memory=False)
  a['stem']=a.cell.str.rsplit('__',n=1).str[0];bad=a[~a.gate_passed.astype(bool)]
  print('acct bad cells',bad.cell.nunique(),bad.stem.nunique(),bad.reason.value_counts().to_dict(), 'over bound',bad[bad.reason.astype(str).str.contains('bound')].cell.nunique(),a[a.rate>a.bound].cell.nunique(),a[a.rate>a.bound].stem.nunique())
x=pd.read_pickle('t.pkl');x=x[x.term=='W1']
print(x.assign(d=x.c1-x.c0,w=x.w1/8000,ow=x.w0/8000)[x.J.isin([9,10,15])].groupby(['arm','fit','J'])[['c0','c1','d','ow','w']].agg({'c0':'mean','c1':'mean','d':['mean','min'],'ow':'max','w':['mean','max']}).round(4).to_string())
y=x[x.J>=9];print(len(y)*2,(y.w1/8000).max())
