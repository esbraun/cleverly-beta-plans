from sweep import *
for n in (312,):
 for i in range(230,270):
  d=frame(pattern(n,0.,1.),seed=i);s=.15+.25*d.W.to_numpy()
  run=hold(d.assign(S=s),"log_ratio",cross_fit=True,n_folds=3)
  for u,c in [(1,7e-5),(1,1.4e-5),(1,1.6e-6),(.7,4e-6),(1.4,2e-5),(1,.016)]:
   try:
    a=run(s*u,s*u+c)
    print(i,u,c,int(a.status==a.compared.status=="supported"),int(a.span["rank"]),a.span["reduced"],a.span["out_of_span"],*(j for _,_,e in a.rows() for j in [e.psi,e.plugin_std_error]))
   except Exception as x:print(i,u,c,0,0,type(x).__name__)
