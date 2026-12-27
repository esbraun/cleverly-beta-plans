import sys; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
import surv,oth,pandas as pd,glob
from joblib import Parallel,delayed
J=[delayed(surv.one)(l,s) for l in('lt-group-identity','lt-dose24-identity','lt-dose40-identity','lt-late24-identity','lt-late40-identity') for s in range(200)]
J+=[delayed(oth.hazone)(l,s) for l in('group-identity','dose24-identity','late24-identity') for s in range(150)]
t=pd.DataFrame(sum(Parallel(4)(J),[])); L=[t[t.coef>=0]]
for q in('u3','u4','v1','v2','v3'):
    z=pd.read_pickle('%s.pkl'%q); z=z[z.coef>0]; L.append(z)
t=pd.concat(L); t=t[t.shown.astype(bool)]; t['bin']=pd.cut(t['c0.9'],[-1,.01,.05,.1,.2,.3,.5,.7,1.01]); t['cov']=t['cov'].astype(float)
t['lc']=t.law+'_'+t.coef.astype(int).astype(str)
g=t.groupby(['lc','bin'],observed=True)['cov'].agg(['size','mean']); u=g.apply(lambda r:f"{int(r['size'])}:{r['mean']:.2f}",axis=1).unstack().fillna('')
pd.set_option('display.width',250); print(u.to_string()); print(t.groupby('bin',observed=True)['cov'].agg(['size','mean']))
