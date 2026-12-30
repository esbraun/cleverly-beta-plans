"""Run from a worktree. Use original probe designs and draws, no switches and no nested workers."""
import sys, pickle, json, runpy, warnings
from pathlib import Path
from collections import Counter,defaultdict
import numpy as np
import cleverly
assert Path(cleverly.__file__).resolve().is_relative_to(Path('src').resolve())
p=Path(__file__).resolve().parents[2]/'probes'
folder=Path('../scratch')
tree='base' if Path.cwd().name=='base' else 'new'
def probe(path,*args):
 sys.argv=[str(path),*map(str,args)]
 runpy.run_path(str(path),run_name='__main__')
if sys.argv[1]=='fits':
 probe(p/'third/ordinary3.py',folder/('ord_'+tree),0,1)
 for more in [False, True]:
  path=p/'fourth/sweep.py'
  s=path.read_text().replace('with P(4) as p: R=dict(p.map(one,jobs))','R=dict(map(one,jobs))').replace('ec.FALL=fall; pt.TARGETING_SPAN_RTOL=cut','assert pt.TARGETING_SPAN_RTOL==cut')
  s=s.replace('e.psi,e.plugin_std_error)','e.psi,e.plugin_std_error,e.supplies_inference,e.support.label,e.inference)')
  out=folder/(('m_' if more else 's_')+tree+'.json')
  sys.argv=[str(path),str(out)]+(['more'] if more else [])
  exec(compile(s,str(path),'exec'),{'__name__':'__main__'})
  print(out,flush=True)
 sys.exit()
g=defaultdict(list);cnt=Counter()
def check(k,scale,r,t,x,y):
 assert len(x)==len(y)
 full=scale=='difference' or r==t==(6 if k=='shift' else 5 if len(x)==3 else 8)
 cnt[k,scale,r,t]+=1
 for j,(a,b) in enumerate(zip(x,y)):
  if a[2:]!=b[2:]:cnt[k,'status or inference changes']+=1
  assert not(a[2] and a[3]=='supported' and (not b[2] or b[3]!='supported')),(k,a,b)
  gap=np.abs(np.subtract(a[:2],b[:2]))/(b[1] if k=='shift' else a[1])
  paired=j==6
  g[k,scale,r,t,paired].append(gap)
  if full:assert gap[0]<=1e-6 and (gap[1]<=1e-6 or (paired and scale=='log_ratio')),(k,j,gap)
a,b=(pickle.loads((folder/f'ord_{v}.0').read_bytes()) for v in ('base','new'))
assert len(a)==2288 and a.keys()==b.keys()
for key,u in a.items():
 v=b[key]
 if isinstance(u,str):
  print('BASE failure',key,u,'new',v if isinstance(v,str) else v['status']);continue
 assert not isinstance(v,str),key
 def rows(obj):return [[psi,se,ok,label,inf] for _,_,psi,se,inf,label,ok in obj['rows']]
 check('ordinary',key[1],u['span']['rank'],v['span']['rank'],rows(u),rows(v))
files=[]
for part in ('s','m'):
 a,b=(json.loads((folder/f'{part}_{v}.json').read_text()) for v in ('base','new'))
 assert a.keys()==b.keys()
 for key,u in a.items():
  for name,x in u.items():
   y=b[key][name.replace('old','new')]
   if name.startswith('shift') and x[0]!='failed':
    assert y[0]!='failed',(key,name)
    check('shift','log_ratio',x[1],y[1],x[3],y[3])
 for v,d in [('base',a),('new',b)]:
  for pairs in d.values():
   for row in pairs.values():
    if row[3]:row[3]=[t[:2] for t in row[3]]
  files.append(folder/f'{part}_{v}_numeric.json')
  files[-1].write_text(json.dumps(d))
print(cnt)
for k,values in g.items():print(k,len(values),np.max(values,axis=0))
probe(p/'third/ordinary3_compare.py',folder)
probe(p/'fourth/sweep_compare.py',*files)
