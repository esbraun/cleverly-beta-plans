from sweep import *
for i in (22,165):
 d=frame(pattern(240,0.,1.),seed=i);s=(d.W.to_numpy()>0)*1.
 run=hold(d.assign(S=.15+.25*d.W),"log_ratio",cross_fit=True,n_folds=3)
 a=run(s,s+1e-8*np.random.default_rng(1000+i).normal(size=240))
 print(i,a.status,a.compared.status,a.span["rank"])
 for _,name,e in a.rows():
  print(name,e.support.label,e.inference,[p.row_count for p in e.deciding])
