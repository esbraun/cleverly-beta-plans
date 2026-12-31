import os, sys, gzip, pickle, importlib.util, io, contextlib
from types import SimpleNamespace as NS
from pathlib import Path
from unittest.mock import patch
from tests.studies import msm_cumulative_bound as study, msm_cumulative_bound_properties as p
from tests.studies.evidence import replication as rep
from cleverly.exceptions import DataError
from cleverly.validation._failures import recordable
import numpy as np
sys.modules['fcntl']=NS(flock=lambda *args:None,LOCK_EX=1,LOCK_NB=2)
spec=importlib.util.spec_from_file_location('wrapper','plans/rows/X338/run_shard.py')
w=importlib.util.module_from_spec(spec)
with patch.object(os,'sysconf',lambda k:1,create=True): spec.loader.exec_module(w)
w.left=lambda f:[]
w.usage=lambda pid:(0,0)
w.STEP=0
root=Path('scratch/standin2')
msg=Path('scratch/fitlog.txt').read_text().splitlines()[0].split(' ',2)[2]
def compare():
 study._check(NS(first_order_curve=np.array([1.,2.])),np.zeros(2),None,None)
def record(stream='Rare',i=501,error=msg):
 def fail(*args):
  if error is None: compare()
  raise DataError(error)
 plan=rep._Plan(fail,None,None,None,'properties',p.study.SUBJECT,None)
 task=rep._Task(None,0,i,p._cell_of((stream,i,4000,2)),None,'t')
 return rep._fit(plan,task)[1]
def check(tag,records,when='before',code=0):
 out=root/tag
 folder=out/'shard-2'/'checkpoints'
 folder.mkdir(parents=True,exist_ok=True)
 def write():
  for i,r in enumerate(records):
   with gzip.open(folder/f'{i}.pkl.gz','wb') as f: pickle.dump((None,r),f)
 if when=='before':write()
 class Child:
  pid=123
  returncode=code
  def __init__(self,*args,**kwargs):
   if when!='before':write()
  def poll(self):self.n=getattr(self,'n',0)+1;return None if when=='during' and self.n==1 else code
  def wait(self,*args):return code
 sys.argv=['wrapper','2/8',str(out)]
 with patch.object(w.subprocess,'Popen',Child),patch.object(os,'killpg',lambda *a:None,create=True),patch.object(w.signal,'SIGKILL',9,create=True),contextlib.redirect_stdout(io.StringIO()):
  res=w.main(); print(tag,res,sys.stdout.getvalue()[:120],file=sys.stderr) if when=='during' else None; return res
ok=record()
print(ok)
streams=[s for s in p.law.STREAMS if study.gates(s)]
print(len(streams),sum(study.draws(s) for s in streams))
print('gated with allowed Rare first', [check(s,[ok,record(s)]) for s in streams])
print('accepted',check('allowed',[ok,record(i=2517,error=msg.split('GLM:')[0]+'GLM: the binomial fit did not converge in 100 Newton steps. The usual cause is separation: a design cell whose rows all hold one label')]))
for tag,r in [('id',record(i=502)),('node',record(error=msg.replace('node 2','node 1'))),('plan',record(error=msg.replace('always','first'))),('compare',record(error='the two calculations decide differently')),('primary',dict(ok,group_id='primary/c4_open/r000000150',replicates='150'))]:
 print(tag,[check(tag+k,[ok,r],k) for k in ['before','during','after']])
try: record(error=None)
except AssertionError as e: print('actual comparison',type(e).__name__,recordable(e),check('fatal',[ok],'after',1))
print('other message',check('other',[record(error=msg.split('GLM:')[0]+'GLM: different failure. The usual cause is separation')]))
