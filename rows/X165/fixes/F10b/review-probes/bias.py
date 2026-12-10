import pandas as pd, numpy as np, sys
r=pd.read_csv(sys.argv[1])
key=['stream','law','n','gen_band','chunk','draw']
r['err']=r.estimate-r.truth
w=r.pivot_table(index=key,columns='arm',values=['err','std_error','status','k_eff'],aggfunc='first')
for n in (500,2000):
  d=w[w.index.get_level_values('n')==n]
  for a,b in [('glm_k2','glm_k10'),('spline_k2','spline_k10')]:
    m=(d[('status',a)]=='ok')&(d[('status',b)]=='ok')&(d[('k_eff',b)]>=5)&(d[('k_eff',b)]<20)
    e=d[m]
    diff=(e[('err',a)]-e[('err',b)]).astype(float)
    print(n,a,'mean err %.4f %.4f'%(e[('err',a)].astype(float).mean(),e[('err',b)].astype(float).mean()),
      'mean diff %.4f se %.4f'%(diff.mean(),diff.std()/np.sqrt(len(diff))), 'median diff %.4f'%diff.median())
    # by law
    for law,g in e.groupby(level='law'):
        dd=(g[('err',a)]-g[('err',b)]).astype(float)
        sa=g[('err',a)].astype(float).std(); sb=g[('err',b)].astype(float).std()
        print('   ',law,len(g),'diff mean %.4f (se %.4f) sdA/sdB %.3f/%.3f meanSE %.3f'%(dd.mean(),dd.std()/np.sqrt(len(dd)),sa,sb,g[('std_error',a)].astype(float).mean()))
