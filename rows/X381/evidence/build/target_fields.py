"""Compare raw bytes at each leaf of the two targeting results, including their parent fits."""
import hashlib,pickle,dataclasses,numpy as np,warnings,runpy
from pathlib import Path
from tests.unit import test_targeting_curves as t
from cleverly.inference._projection_leverage import Corrected
warnings.simplefilter('ignore')
def walk(name,x):
 if isinstance(x,dict):
  for k,v in x.items():walk(name+'.'+str(k),v)
 elif isinstance(x,(tuple,list)):
  for i,v in enumerate(x):walk(name+'.'+str(i),v)
 elif dataclasses.is_dataclass(x):
  for f in dataclasses.fields(x):
   if isinstance(x,Corrected) and f.name=='rows':continue
   walk(name+'.'+f.name,getattr(x,f.name))
 elif isinstance(x,np.ndarray) and x.dtype.hasobject:walk(name,x.tolist())
 else:
  if isinstance(x,np.ndarray):v=repr((x.shape,x.dtype.str)).encode()+x.tobytes()
  elif isinstance(x,(str,float,int,bool,type(None),np.generic)):v=pickle.dumps(x,protocol=5)
  else:v=type(x).__name__.encode()
  fields[name]=hashlib.sha256(v).hexdigest()
fields={}
walk("rank",t._exact_curve())
walk("copy",runpy.run_path(str(Path(__file__).with_name("shared.py")))['r'])
folder=Path('../scratch')
key=Path.cwd().name
(folder/(key+'.fields')).write_bytes(pickle.dumps(fields))
print(len(fields))
if key=='tmle':
 ref=pickle.loads((folder/'base.fields').read_bytes())
 diff=[k for k in sorted(fields.keys()|ref.keys()) if fields.get(k)!=ref.get(k)]
 print('different',len(diff),diff[:15])
