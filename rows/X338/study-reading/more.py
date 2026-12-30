from tests.studies import _msm_cumulative_bound_law as law, msm_cumulative_bound as s, msm_cumulative_bound_pilot as p
import numpy as np,pandas as pd
from unittest.mock import patch
from pathlib import Path
from tempfile import mkdtemp
import inspect,ast
print('data overlap check')
seen={}
collisions=0
for ph in (1,2):
 for j,key in enumerate(law.STREAMS,1):
  for i in range(s.draws(key,ph)):
   state=np.random.SeedSequence([338903,ph,j,i,1]).generate_state(4).tobytes()
   if ph==1:seen[state]=1
   elif state in seen:collisions+=1
print('unique pilot states',len(seen),'shared declared',collisions)
del seen
out=Path(mkdtemp(dir='scratch'))
(out/'blocks').mkdir()
a=('C4',0,50)
with patch.object(s,'pair',side_effect=ValueError('bad')) as fake:
 p._fit(a,out)
 df,f=p.read(out,[a])
 print('failed block',len(f),len(df),df.columns.tolist(),fake.call_count)
 try:print(df['seconds'].sum())
 except KeyError as e: print('shard summary KeyError',e)
class Pool:
 def __init__(self,jobs):print('jobs',jobs)
 def __enter__(self):return self
 def __exit__(self,*args):pass
 def submit(self,func,b,folder):return b
def submitted(tasks):
 print('queued before any result',len(tasks));return []
with patch.object(p,'ProcessPoolExecutor',Pool),patch.object(p,'as_completed',submitted):
 p.fit(out,p.blocks(p.STREAMS,(1,8)),4)
 p.fit(out,p.blocks(p.STREAMS),3)
print('main calls',[ast.unparse(n.func) for n in ast.walk(ast.parse(inspect.getsource(p.main))) if isinstance(n,ast.Call)])
print('resource controls',[(name,name in inspect.getsource(p)) for name in ['monotonic','memory','timeout','rss','170','budget']])
print('12 GB fallback reserved CPU per worker',118*1.30/8/3)
from math import lgamma,exp,log,log1p,fsum
n,k,rate=27000,24427,.89
print('independent adverse tail',fsum(exp(lgamma(n+1)-lgamma(j+1)-lgamma(n-j+1)+j*log(rate)+(n-j)*log1p(-rate)) for j in range(k,n+1)))
print('pilot brief sizes',sum(s.draws(k,1) for k in p.STREAMS),len(p.blocks(p.STREAMS)))
from tests.unit import test_msm_cumulative_bound_design as t
for key in ('C4','S1','Mix','E1'):
 x=t._rows(key,s.draws(key),**t.GOOD[key])
 print(key,'off/always mismatches')
 for on in [False,True]:
  z=x.copy()
  mask=z.arm=='bounded'
  z.loc[mask,'shown']=int(not on)
  z.loc[mask,'status']=s.TRUNCATED if on else 'influence_curve'
  try:print(on,s.gate_table(z).verdict.tolist())
  except ValueError as e:print(on,str(e))
x=t._rows('S1',16000,hit=1.)
x.loc[(x.arm=='bounded')&(x.replicate>=13958),'covered']=0
print('full conflict',s.gate_table(x).iloc[1][['first','hits','eligible','conflict','verdict']].to_dict())
print('raw columns',s.RECORD_COLUMNS)
print('O audit bits',s.FACTS)
print('false .03',5600-5420,(5600/6000-5420/6000)<=.03)
