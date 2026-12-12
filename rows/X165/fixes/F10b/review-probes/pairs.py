import pandas as pd, numpy as np, sys
r=pd.read_csv(sys.argv[1])
key=['stream','law','n','gen_band','chunk','draw']
w=r.pivot_table(index=key,columns='arm',values=['estimate','std_error','effective_df','covered','wald_covered','truth','k_eff','status'],aggfunc='first')
def rob(x):
    q=np.subtract(*np.percentile(x,[75,25])); return q/1.349
for n in (500,2000):
  for a,b in [('glm_k2','glm_k10'),('spline_k2','spline_k10'),('glm_k1','glm_k10')]:
    d=w[w.index.get_level_values('n')==n]
    ok=(d[('status',a)]=='ok')&(d[('status',b)]=='ok')
    ke=d[('k_eff',b)]
    m=ok&(ke>=5)&(ke<20)
    d=d[m]
    ea=(d[('estimate',a)]-d[('truth',a)]).astype(float); eb=(d[('estimate',b)]-d[('truth',b)]).astype(float)
    sa=d[('std_error',a)].astype(float); sb=d[('std_error',b)].astype(float)
    print(n,a,b,'pairs',len(d),'SD %.3f %.3f'%(ea.std(),eb.std()),'robSD %.3f %.3f'%(rob(ea),rob(eb)),
      'RMS SE %.3f %.3f'%(np.sqrt((sa**2).mean()),np.sqrt((sb**2).mean())),'meanSE %.3f %.3f'%(sa.mean(),sb.mean()),
      'mdf %.1f %.1f'%(d[('effective_df',a)].astype(float).median(),d[('effective_df',b)].astype(float).median()),
      'cov %.3f %.3f'%(d[('covered',a)].astype(float).mean(),d[('covered',b)].astype(float).mean()),
      'wald %.3f %.3f'%(d[('wald_covered',a)].astype(float).mean(),d[('wald_covered',b)].astype(float).mean()),
      'diffSD %.3f'%(ea-eb).std(), 'excessvar %.4f'%(ea.var()-eb.var()),
      'discord %.3f'%((d[('covered',a)]!=d[('covered',b)]).mean()))
