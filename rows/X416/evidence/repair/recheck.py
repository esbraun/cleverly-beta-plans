"""X416 build review: failing cases on 69cd14d4. Run from the library root: PYTHONPATH=. python <this file>."""
import time,json,numpy as np,pandas as pd,sys,itertools
from pathlib import Path
from tempfile import TemporaryDirectory
from tests.studies.evidence import properties as P, shards, reading, replication as core
from tests.studies.evidence.inference import binary_pairs, clopper_pearson as cp
def old(v): a=np.asarray(v); return (a!=0).astype(float)
def vec(v):
    a=np.asarray(v)
    if a.dtype.kind in 'biuf':
        if not ((a==0)|(a==1)).all(): raise ValueError
        return a.astype(float)
    return np.fromiter(map(reading.bit,a),float,len(a))
x=np.random.default_rng(1).integers(0,2,2_000_000); 
for n,f in(('main',old),('build',P._flags),('vector',vec)):
    t=time.perf_counter(); r=f(x); print('flags 2M',n,round(time.perf_counter()-t,3))
def plan(n=6,total=2,losses='account',lab='a',machine=None,ids=None):
    T=[]
    for i in range(n):
        req=dict(coordinates={'i':i},phase='p',stream='s',recipe='r',seed=i,options={},scenarios=['f/c'])
        T.append(shards.Task(lab,'c',i,shards.canonical(req),(shards.Output('f','c',i),),shards.contiguous(i,n,total)))
    g={'cov':dict(population='p',indicator='covered',status='withheld',sentinel='zero',legs={'delivered_floor':.1},members=[['f','c',i,''] for i in range(n)])}
    d=dict(study='s',implementation='impl',mode='smoke',cap=None,versions={},inputs={},sources={},external=None,configuration={},schema={},status={},derivations={},failure=losses,gates=g,outputs=[['f','c',i,''] for i in range(n)],machines=[machine or shards.machine_type()],statistics={'x':'y'})
    return shards.Plan('run1','a'*40,shards.canonical(d),total,tuple(T),(('cov','delivered_floor'),),losses)
def fit(t,_):
    if t.replicate==1: raise FloatingPointError('bad')
    return pd.DataFrame({'replicate':[t.replicate],'covered':[1],'withheld':[0]})
def execute(label,keys,root):
    core.fit_replicates(keys,fit,n_jobs=2,label=label,implementation='impl',cell_of=lambda t:t.cell,replicate_of=lambda t:t.replicate,seed_of=lambda t:t.replicate,scenarios_of=lambda t:'f/c')
def said(f):
    try: return 'ok '+repr(f())[:150]
    except Exception as e: return type(e).__name__+': '+str(e)[:200]
ident=lambda r: shards.Output('f','c',int(r['replicate'])); val=lambda r:[('cov',r['withheld'],r['covered'])]
from unittest.mock import patch
from tests.canonical import regenerate
if __name__=='__main__':
  with TemporaryDirectory() as d, patch.object(regenerate,'git_state',return_value={'clean':True,'head':'a'*40}), patch.object(regenerate,'python_versions',return_value={}):
    d=Path(d); p=plan()
    # interrupted: task 1 was in flight when the host died
    print('zero', shards.run(p,1,d/'1',seconds=0,execute=execute))
    f=d/'1'/p.checkpoints()[1]; f.parent.mkdir(parents=True,exist_ok=True); f.with_name(f.name[:-7]+'.started').write_text('9\n')
    print('resume', shards.run(p,1,d/'1',seconds=60,execute=execute), shards.run(p,2,d/'2',seconds=60,execute=execute))
    m=lambda: list(shards.merge(p,[d/'2',d/'1']))
    print('merge', [x[2] and x[2]['attempt'] for x in m()])
    print('read after a kill:', said(lambda: reading.read_merged(p,m(),identify=ident,validate=val,direct=lambda t:t.outputs,expand=lambda t,v:v).counts))
    # crash while the sealed root's history is rewritten
    (d/'1'/'.attempts.json.abcdefgh.tmp').write_bytes(b'[')
    print('sealed root, torn history write:', said(lambda: shards.run(p,1,d/'1',seconds=9,execute=execute)))
    (d/'1'/'.attempts.json.abcdefgh.tmp').unlink()
    with patch.dict('os.environ',{'CLEVERLY_MACHINE_TYPE':'cloud-runner'}): print('merge on another machine type:', said(m))
  # witnesses the tests lack
  high={'legs':{'maximum_withheld':.02}}; share=lambda l,p,t:p[0]/p[1]<=t
  print('20 of 1000 withheld passes, one more lost fails:',reading.Counts(1000,20,0,0).passes('maximum_withheld',high,share),reading.Counts(1000,20,0,1).passes('maximum_withheld',high,share))
  ban={'legs':{'delivered_floor':.5}}
  print('ban, all hits: passes, one loss fails:',reading.Counts(10,0,10,0).passes('forbidden',ban,lambda l,p,t:p[0]/p[1]>=t),reading.Counts(10,0,10,1).passes('forbidden',ban,lambda l,p,t:p[0]/p[1]>=t))
  # rule vs enumeration
  bad=c=0
  J={'delivered_floor':lambda p,t:cp(*p,confidence_level=.9).low>=t,'shown_upper':lambda p,t:cp(*p,confidence_level=.9).high<=t}
  for N in range(1,7):
   for W in range(N):
    for H in range(N-W+1):
     for k in range(3):
      got=reading.Counts(N,W,H,k).passes('split',{'legs':{'delivered_floor':.2,'shown_upper':.9},'minimum':1},lambda l,p,t:J[l](p,t))
      T=N+k;S=N-W
      want=cp(H,T,confidence_level=.9).low>=.2 and cp(H+k,S+k,confidence_level=.9).high<=.9 and cp(H,S,confidence_level=.9).high<=.9 and cp(H,N,confidence_level=.9).low>=.2
      c+=1; bad+=got!=want
  print('split rule',c,'wrong',bad)
  t=time.perf_counter(); q=plan(50000,8); print('plan 50k',round(time.perf_counter()-t,1)); t=time.perf_counter(); q.keys((1,8)); q.checkpoints((1,8)); print('keys',round(time.perf_counter()-t,2))
