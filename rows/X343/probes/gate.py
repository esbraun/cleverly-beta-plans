import sys; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
import laws,surv,oth,pt,pandas as pd
from joblib import Parallel,delayed
N=int(sys.argv[1]); J=[delayed(laws.law)(l,s) for l in('k40','bdose@24','bdose@40','big@40','big@60') for s in range(N)]
J+=[delayed(surv.one)(l,s) for l in('lt-dose40-identity','lt-late24-identity') for s in range(N)]
J+=[delayed(oth.hazone)(l,s) for l in('dose40-identity',) for s in range(N)]
J2=[delayed(pt.one)(k,l,s) for k,l in(('msm','bplain@24'),('msm','bdose@24'),('cate','beff@24')) for s in range(N)]
J+=[delayed(oth.end)('blip','eff@20',s) for s in range(N)]
if len(sys.argv)>2: J=[]
t=pd.DataFrame(sum(Parallel(4)(J),[])+(Parallel(4)(J2) if len(sys.argv)>2 else [])); t=t[(t.coef==1)|((t.coef==0)&t.law.str.contains('identity|msm|cate|blip'))]; t=t[t.shown.astype(bool)]
t['w']=t['c0.9']>.1; t['case']=t.const.map({True:'one value',False:''})+(~t.const.astype(bool)&t.top.astype(bool)).map({True:'either way',False:''}); t.loc[t.case=='','case']='varies'
t['cov']=t['cov'].astype(float); print(t.groupby(['law','case']).agg(n=('w','size'),withheld=('w','sum'),coverage=('cov','mean')).to_string())
