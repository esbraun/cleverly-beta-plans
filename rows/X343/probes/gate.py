"""decisions of the rule against the thin rows themselves: gate.py <draws> <kind-law,...>"""
import sys; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
import laws,surv,oth,pt,pandas as pd
from joblib import Parallel,delayed
N=int(sys.argv[1]); J=[]
for l in sys.argv[2].split(','):
    k=l.split('-')[0]
    f=(lambda s,l=l:[pt.one(*l.split('-',1),s)]) if k in('msm','cate') else None
    J+=[delayed(pt.one)(*l.split('-',1),s) if k in('msm','cate') else delayed(oth.end)(*l.split('-',1),s) if k in('sdr','ipq','ips','blip') else delayed(oth.hazone)(l[4:],s) if k=='haz' else delayed(surv.one)(l,s) if k=='lt' else delayed(laws.law)(l,s) for s in range(N)]
o=[]
for z in Parallel(4)(J): o+=z if isinstance(z,list) else [z]
t=pd.DataFrame(o)
if 'err' in t: print(t.err.value_counts().head(3))
one=t.law.str.contains('^(?:sdr|ip|blip|haz|lt|msm|cate)'); t=t[((t.coef==0)&one)|((t.coef==1)&~one)]; t=t[t.shown.astype(bool)&t.const.notna()]
t['w']=t['c0.9']>.1; c=t.const.astype(bool); t['case']='varies'; t.loc[t.top.astype(bool)&t.law.str.contains('^ip'),'case']='either way'; t.loc[c,'case']='silent'; t['cov']=t['cov'].astype(float)
print(t.groupby('law')['cov'].mean().to_string()); print(t[~t.w].groupby('law')['cov'].agg(['size','mean']).to_string())
print(t.groupby(['law','case']).agg(n=('w','size'),withheld=('w','sum'),coverage=('cov','mean')).to_string())
print('silent and shown'); print(t[(t['case']=='silent')&~t.w].groupby('law')['cov'].agg(['size','sum']).to_string())
