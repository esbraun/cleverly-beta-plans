import sys,os,warnings,json,time
from collections import defaultdict,Counter
import numpy as np
from tests.studies.evidence import replication
from tests.studies.evidence.registry import registered
import cleverly.longitudinal.estimator as E
from importlib import import_module
warnings.filterwarnings("ignore")
class Done(BaseException):pass
def audit(ev,args):
 if ev in ("subprocess.Popen","os.system","os.mkdir","os.remove","os.rename","socket.connect") or ev=="open" and args[2]& (os.O_WRONLY|os.O_RDWR|os.O_CREAT):raise PermissionError(ev)
import tempfile
tempfile.gettempdir()
sys.addaudithook(audit)
def take(keys,fit_one,*args,draw=None,**kw):
 got.append((keys,fit_one,draw))
 raise Done
def check(self,state):
 d=state.prepared
 for p in state.plans:
  for t in state.horizons:
   for c in d.cause_labels or (None,):
    y=d.event_by(t,c) if d.is_survival else d.outcome_at(t)
    m=(d.weights>0)&np.isfinite(y)
    rows=m&p.masks(d).following(t)
    x=y[rows]
    freq=Counter(x.tolist())
    stats[p.label,t,c,d.family].append((len(x),freq,bool(len(x) and np.ptp(x)<=8*np.finfo(float).eps*np.max(abs(y[m])))))
 raise Done
E._SequentialEstimator._fit_preflighted=check
for attr in ("fit_primary","fit_replicates","fit_properties"):
 setattr(replication,attr,take)
info=json.load(open('scratch/reg.json'))
records=registered()
out=open if False else sys.stdout
def strings(x):
 return [x] if isinstance(x,str) else sum((strings(y) for y in x),[]) if isinstance(x,(tuple,list)) else []
start=time.time()
import threading,_thread
def timed(limit,fun):
 timer=threading.Timer(limit,_thread.interrupt_main)
 timer.start()
 try:fun()
 except KeyboardInterrupt:print("TIME",k,phase)
 finally:timer.cancel()
for r in records:
 k=r.artifacts.name
 if info[k]['kind']!=0:continue
 if "more" in sys.argv and k not in list(info)[list(info).index("lmtp_ltmle_survival"):]:continue
 print("START",k,flush=True)
 if k=="deep_ltmle_stack" and "more" in sys.argv:continue
 for phase in ('primary','properties'):
  if k=="deep_ltmle_stack" and phase=="properties":sys.exit()
  got=[]
  try:
   if phase=="primary":r.runner().draw_and_fit(replicates=r.replicates,n=r.n,n_jobs=1)
   else:import_module(r.properties_module).generate_property_rows(n_jobs=1)
  except Done:pass
  except Exception as ex:print("ERR",k,phase,str(ex)[:90])
  if not got:print('MISS',k,phase);continue
  for keys,fit,draw in got:
   groups=defaultdict(list)
   for key in keys:groups[tuple(strings(key))].append(key)
   for group,own in groups.items():
    stats=defaultdict(list)
    for key in own[:3 if phase=='primary' else 1]:
     try:timed(5,lambda:fit(key,None if draw is None else draw(key)))
     except Done:pass
     except Exception as ex:print("ERR",k,phase,group,str(ex)[:90]);break
    if not stats:print('EMPTY',k,phase,group)
    for cell,seen in stats.items():
     freq=sum((v for m,v,h in seen),Counter())
     f=np.array(list(freq.values()),float)
     p=f/f.sum()
     chance=np.mean([sum(p**m) if m else 0 for m,v,h in seen])
     print(json.dumps([k,phase,group,cell,len(own),len(seen),min(m for m,v,h in seen),chance,sum(h for m,v,h in seen)],default=str))
  print("END",k,phase,round(time.time()-start),flush=True)
