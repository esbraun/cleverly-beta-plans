import runpy,contextlib,traceback,sys
from sweep import BASE
for f in sys.argv[1:]:
 path="scratch/"+("old" if BASE else "new")+f+".txt"
 with open(path,"w",encoding="utf8",newline="\n") as out,contextlib.redirect_stdout(out):
  try:runpy.run_path("scratch/"+f+".py")
  except Exception:traceback.print_exc(file=out)
 print(path,flush=True)
