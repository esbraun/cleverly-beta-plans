from pathlib import Path
import runpy,contextlib,traceback,sys
for name in sys.argv[1:]:
 p=Path(name) if name.endswith('.py') else Path("scratch",name+".py")
 with Path('scratch',p.stem+'.txt').open('w',newline='\n',buffering=1) as f,contextlib.redirect_stdout(f):
  try:runpy.run_path(str(p))
  except Exception:traceback.print_exc(file=f)
