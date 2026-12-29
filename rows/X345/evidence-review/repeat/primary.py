import numpy as np,pandas as pd,json,re,warnings,sys
from importlib import import_module
from collections import defaultdict,Counter
warnings.filterwarnings('ignore')
def cells(f,k,s):
 x={c.lower():f[c].to_numpy() for c in f}
 y,a=x['y'],x['a']
 keep=np.isfinite(y)&pd.notna(a)
 if 'delta' in x:keep &= x['delta']==1
 if k.startswith('adaptive_tmle'):keep &= x['s']==1
 if k in ('tmle_cde','learned_rule_intermediate'):keep &= x['z']==int('z1' in s)
 tol=8*np.finfo(float).eps*np.max(abs(y[keep]),initial=0)
 masks={'all':keep}
 if k=='adaptive_iptw_pairing' and s.startswith('st_'):
  masks.update({str(v):keep&(x['v']==v) for v in pd.unique(x['v'])})
 if k=='targeting_curves':
  for col in ('s','s_b'):
   order=x[col].argsort()[::-1]
   z=np.empty(len(y),int);z[order]=np.arange(len(y))
   for j in range(1,10):
    top=z<len(y)*j//10
    masks[col+'top'+str(j)]=top;masks[col+'low'+str(j)]=~top
   for j in range(5):masks[col+'g'+str(j)]=z//(len(y)//5)==j
 for arm in pd.unique(a[keep]):
  for label,m in masks.items():
   v=y[m&(a==arm)]
   yield str(arm)+'/'+label,v,tol
def screen(k,s,n,R,draw,full):
 stats=defaultdict(Counter);sizes=defaultdict(list);hits=defaultdict(list)
 for i in range(R if full else min(R,30)):
  f=draw(s,n,i)[0]
  for key,v,tol in cells(f,k,s):
   if i<30:
    sizes[key].append(len(v))
    if len(np.unique(v))<100:stats[key].update(v.tolist())
   if len(v)<=1 or np.ptp(v)<=tol:hits[key].append(i)
 for key,ms in sizes.items():
  a=np.array(list(stats[key].values()),float)
  p=a/a.sum() if len(a) else np.zeros(1)
  prob=np.mean([sum(p**m) if m>1 else 1 for m in ms])
  print(k,s,key,R,i+1,min(ms),format(prob,'.4g'),len(hits[key]),hits[key][:3])
d=json.load(open('scratch/reg.json'))
for k,r in sorted(d.items(),key=lambda z:z[0]=='adaptive_tmle_trial'):
 if r['kind'] not in (1,2):continue
 full=bool(re.search('adaptive_|tmle_cde|mediation|intermediate|score_assessment|targeting_curves|known_score_att|outcome_floor_targeting|few_cluster_point_estimands',k))
 if (sys.argv[1]=='full')!=full:continue
 for s,(n,R) in r['sizes'].items():
  try:screen(k,s,n,R,import_module(r['module']).draw_scenario,full)
  except Exception as err:print('MISS',k,s,str(err)[:100])
