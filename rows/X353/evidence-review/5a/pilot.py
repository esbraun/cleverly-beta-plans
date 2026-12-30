from screen import pd,D,shipped
from tests.studies import few_cluster_longitudinal_pilot as P
f=shipped().set_index(['family','design','kind']).ship.to_dict()
x=pd.read_csv(D/'pilot-cells.csv.gz',nrows=1)
print(x.columns.tolist())
for name in ['k3_l2_censored_survival','k2_l2_censored_end','k3_l2_censored_competing']:
 x=pd.concat([t[t.design==name] for t in pd.read_csv(D/'pilot-cells.csv.gz',chunksize=5000,low_memory=False)],ignore_index=True)
 print(name,len(x))
 def read(x):
  return P.gates_table(x).set_index(['fit','sizes','clusters','estimand'])
 a=read(x)
 y=x.copy()
 y.paired_ratio/=1.01
 y.se_ratio*=1.01
 b=read(y)
 print('step pairs',P.step_pairs_needed(x),P.step_pairs_needed(y))
 print('changed',a.ne(b.reindex(a.index)).sum().to_dict())
 active=x[x.apply(lambda r:r.clusters>=f[r.family,name,r.kind],axis=1)].set_index(['fit','sizes','clusters','estimand'])
 u=a.join(active[['kind']],how='inner').join(b,suffixes=('','_new'))
 d=u[u.gated&u.gated_new&~u.licensed&u.licensed_new]
 print('newly licensed above floor',len(d),d.kind.value_counts().to_dict())
 if len(d): print(d.index[0])
