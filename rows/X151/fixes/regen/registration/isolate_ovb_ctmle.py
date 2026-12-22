import sys,numpy as np,pandas as pd,warnings; warnings.filterwarnings('ignore')
from cleverly.estimators import TMLE
from tests.studies import omitted_variable_bound_plugin_properties as P, ctmle_oat_per_arm_parametric_properties as C
import inspect
S=sys.argv[1]
g=lambda d,k:pd.read_pickle(f'{S}/{d}_{k}.pkl').set_index(['replicate','cell']).std_error
o,n=g('omitted_variable_bound_plugin','old'),g('omitted_variable_bound_plugin','new'); R=[]
toks=[k[1] for k in {tuple(x) for x in [(s,t) for s in ['binary_unbalanced'] for t in ('ate','att','atc')]}]
for tok in ['atc']:
  for r in range(40):
    d={}
    for fl in(True,False):
        TMLE._calibrates_variance=fl
        dr=P._draw('binary_unbalanced',tok,r)
        for row in P._replicate('binary_unbalanced',tok,r,dr):
            if 'correctly' in row['cell']: d.setdefault(row['cell'],{})[fl]=row['std_error']
    for k,v in d.items(): R.append((k,v[True]/n[r,k],v[False]/o[r,k],v[True]/v[False]))
print(pd.DataFrame(R,columns=['k','replay','nocal/old','cal/nocal']).groupby('k').agg(['mean','min','max']).round(4).to_string())
TMLE._calibrates_variance=True
a,b=[pd.read_pickle(f'{S}/ctmle_oat_per_arm_parametric_{k}.pkl') for k in('old','new')]
a=a[a.cell=='kappa_cubic__ey0__corrected'];b=b.loc[a.index]
q=(b.std_error/a.std_error).groupby(b.replicate).first().sort_values(); reps=list(q.index[-6:])+list(q.index[len(q)//2:len(q)//2+3])
grp=[k for k in C.GROUPS if k.startswith('kappa')]; print(grp,q.quantile([.5,.7,.8,.9,.95,.99]).round(3).tolist())
sd=a.estimate.std(); w=q>1.02; e=b.set_index('replicate'); eo=a.set_index('replicate')
for m,l in((w,'ratio>1.02'),(~w,'rest')):
    i=q.index[m]; print(l,len(i),'cover new',e.covered[i].mean(),'old',eo.covered[i].mean(),'mean SE/SD all',(e.std_error[i].mean()/sd).round(3),(eo.std_error[i].mean()/sd).round(3),'local SD/SD',(e.estimate[i].std()/sd).round(3), 'labelled',e.sparse_arm[i].mean())
for r in reps:
    key=(grp[0],int(r)); f=C._draw(key); G=C.GROUPS[grp[0]]
    for fit in G.fits:
        if 'cubic' not in fit.name and len(G.fits)>1: continue
        res=C.fit_cleverly(f,fit); est=res['ey0']; ic=res.influence_curves['ey0']; raw=np.std(ic,ddof=1)/np.sqrt(len(ic))
        print(r,fit.name,'new',round(e.std_error[r],4),'old',round(eo.std_error[r],4),'raw',round(raw,4),'factor',round(est.plugin_std_error/raw,3), getattr(est,'arm_count',None))
