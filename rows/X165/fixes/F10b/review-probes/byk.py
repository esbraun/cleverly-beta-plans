import pandas as pd, numpy as np, sys
r=pd.read_csv(sys.argv[1])
key=['stream','law','n','gen_band','chunk','draw']
r['err']=r.estimate-r.truth
w=r.pivot_table(index=key,columns='arm',values=['err','std_error','status','k_eff','covered'],aggfunc='first')
bins=[0,5,8,12,20,1e9]
for n in (500,2000):
  d=w[w.index.get_level_values('n')==n]
  for a,b in [('glm_k2','glm_k10'),('spline_k2','spline_k10')]:
    m=(d[('status',a)]=='ok')&(d[('status',b)]=='ok')
    e=d[m].copy()
    kb=pd.cut(e[('k_eff',b)].astype(float),bins)
    for k,g in e.groupby(kb,observed=True):
        dd=(g[('err',a)]-g[('err',b)]).astype(float); se=g[('std_error',b)].astype(float)
        print(n,a,k,len(g),'Vsplit/SE2 %.3f'%(dd.var()/(se**2).mean()),'cov %.3f %.3f'%(g[('covered',a)].astype(float).mean(),g[('covered',b)].astype(float).mean()))
