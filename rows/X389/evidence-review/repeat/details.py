from pathlib import Path
s=Path('scratch/whole.py').read_text()
s=s[:s.index('   print(tag,\'warnings')] + """   print(tag,w==old)
   inspect_diff(b,loads(dumps(r)),tag)
""" + s[s.index(' except Exception'):]
from dataclasses import is_dataclass
from collections.abc import Mapping
def inspect_diff(a,b,key):
 if joblib.hash(a)==joblib.hash(b):return
 if is_dataclass(a) and type(a)==type(b):
  for f1 in fields(a):inspect_diff(getattr(a,f1.name),getattr(b,f1.name),key+'.'+f1.name)
 elif isinstance(a,Mapping) and tuple(a)==tuple(b):
  for k in a:inspect_diff(a[k],b[k],key+'[]')
 elif isinstance(a,(tuple,list)) and len(a)==len(b):
  for i,(u,v) in enumerate(zip(a,b)):inspect_diff(u,v,key+str(i))
 else: print(key,str(a)[:55],str(b)[:55])
exec(s)
