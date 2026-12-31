from common import *
from types import SimpleNamespace
from concurrent.futures import Future
# Synchronous simulation: no processes or real sleep. A busy worker finishes twice first.
class Pool:
 def __init__(self,n): pass
 def __enter__(self): return self
 def __exit__(self,*args): pass
 def submit(self,fn,block,out):
  task=Future(); task.index=block[1]; task.action=lambda:fn(block,out)
  dispatched.append((task.index,clock[0]))
  return task
def wait(tasks,return_when):
 task=min(tasks,key=lambda t: [0,2,1,3,4].index(t.index))
 task.set_result(task.action())
 return {task},tasks-{task}
def work(block,out):
 clock[0]+=1
 return dict(worker=block[1]%n,failures=[],memory=mem[block[1]],elapsed=1,cpu=1)
for n,mem,lim in [(2,[7,1,7,1,1],{}),(1,[1]*5,{'hours':2/3600}),(1,[1]*5,{'cpu_hours':2/3600}),(1,[1]*5,{'memory':1})]:
 clock=[0];dispatched=[]
 with patch.object(p,'ProcessPoolExecutor',Pool),patch.object(p,'wait',wait),patch.object(p,'_fit',work),patch.object(p,'time',SimpleNamespace(monotonic=lambda:clock[0])):
  reason=p.fit(temp(),[('C5',i,i+1) for i in range(5)],n,p.Limits(**lim))
  print('workers',n,'limits',lim,'stop',repr(reason),'dispatch (id, time)',dispatched)
# Real records with deterministic wall clock
with pytest.MonkeyPatch.context() as m:
 d=temp();calls=t.given_fits.__wrapped__(m,d)
 m.setattr(p,'ProcessPoolExecutor',Pool)
 m.setattr(p,'wait',wait)
 clock=[0];dispatched=[]
 m.setattr(p,'time',SimpleNamespace(monotonic=lambda:clock[0],process_time=lambda:0))
 orig=s.pair
 def advance(*a):
  clock[0]+=1
  return orig(*a)
 m.setattr(s,'pair',advance)
 chosen=[('C5',i,i+1) for i in range(5)]
 for _ in range(5):
  cause=p.fit(d,chosen,1,p.Limits(hours=1.5/3600))
  print('timed',repr(cause),list(calls))
 print('timed failures',p.read(d,chosen)[1].replicate.tolist())
