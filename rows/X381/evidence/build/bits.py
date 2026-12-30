"""Outside assessment, hash the numerical records including the design and coefficient reads."""
import hashlib, pickle, runpy, warnings, dataclasses
import numpy as np, pytest
from pathlib import Path
from cleverly.inference._projection_leverage import Corrected
from tests.unit import test_projection_pull_factors as p, test_replicate_projection_fits as r
from tests.unit import test_longitudinal_projection_pieces as l, test_targeting_curves as t
from tests.unit import test_blip_projection_record as b
warnings.simplefilter("ignore")
# The only two differing leaves in target_fields.py were created_utc. Supply the same clock.
from cleverly import provenance
from datetime import datetime
class Clock(datetime):
 @classmethod
 def now(cls,tz=None):return cls(2026,12,30,tzinfo=tz)
provenance.datetime=Clock
def pack(a):
 if isinstance(a,np.ndarray): return (a.shape,a.dtype.str,a.tobytes() if not a.dtype.hasobject else pack(a.tolist()))
 if isinstance(a,dict):return [(str(k),pack(v)) for k,v in a.items()]
 if isinstance(a,(tuple,list)): return [pack(x) for x in a]
 if dataclasses.is_dataclass(a): return [(f.name,pack(getattr(a,f.name))) for f in dataclasses.fields(a) if not(isinstance(a,Corrected) and f.name=='rows')]
 if isinstance(a,(str,float,int,bool,type(None),np.generic)): return a
 return type(a).__name__
reads=[]
def hook(method):
 def capture(self,*args,**kw):
  assert getattr(self,'rows',None) is None
  out=method(self,*args,**kw)
  reads.append((self,out))
  return out
 return capture
Corrected.coefficient=hook(Corrected.coefficient)
Corrected.keeping=hook(Corrected.keeping)
def report(case,result):
 if hasattr(result,'estimates') and type(result).__name__!='TargetingCurve':
  result=[(name,e.psi,e.influence_curve,e.plugin_std_error,e.inference,e.support.label,e.deciding) for name,e in result.estimates.items()]
 print(case,len(reads),hashlib.sha256(pickle.dumps(pack((result,reads)),protocol=5)).hexdigest(),flush=True)
 reads.clear()
# Include the entire estimate mapping returned by the point-fit helper.
spied=p._spied
def capture(*a,**kw):
 result,calls=spied(*a,**kw)
 reads.append(result.estimates)
 return result,calls
p._spied=capture
for case in p.CASES:
 with pytest.MonkeyPatch.context() as m:report(case,p._fit(p.frame.__wrapped__(),case,m))
for kind in ['cluster','JK1','JKn','BRR']:
 report(kind,r.point(r.units()) if kind=='cluster' else r.point(*r.design(r.units(),kind)))
for case,call in l.CASES.items():
 result=call()
 report(case,[(f.corrected,f.influence_curves) for f in result.msm_fits])
report('blip',b._fit())
report('rank',t._exact_curve())
for variance in ('jackknife','refit'): report(variance,r.spread(r.THIN,variance))
run=runpy.run_path(str(Path(__file__).with_name("shared.py")))
reads.clear() # assessment and rank are separate reports
report('excluded copying row',run['r'])
