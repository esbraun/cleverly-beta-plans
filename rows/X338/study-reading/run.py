import runpy,contextlib,sys,gc
from pathlib import Path
for name in sys.argv[1:]:
 with Path('scratch',name+'.out').open('w',encoding='utf8',newline='\n') as f,contextlib.redirect_stdout(f):
  runpy.run_path('scratch/'+name+'.py')
 gc.collect()
 print(name,'complete',flush=True)
