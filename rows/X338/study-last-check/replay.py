import sys,os,contextlib,runpy,types,traceback
from pathlib import Path
import cleverly,pyarrow as pa
pa.set_cpu_count(1);pa.set_io_thread_count(1)
assert Path(cleverly.__file__).resolve()==Path("tmle/src/cleverly/__init__.py").resolve()
try: import resource
except ImportError:
 print('native resource unavailable')
 sys.modules["resource"]=types.SimpleNamespace(RUSAGE_SELF=0,getrusage=lambda _:types.SimpleNamespace(ru_maxrss=1024**2))
for name in sys.argv[1:]:
 with Path("scratch",name+".out").open('w',encoding='utf8',newline='\n',buffering=1) as f,contextlib.redirect_stdout(f):
  try: runpy.run_path('scratch/'+name+'.py')
  except Exception:
   traceback.print_exc(file=f)
   raise
 print(name,'done')
