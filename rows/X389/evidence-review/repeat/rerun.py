import sys,traceback
from pathlib import Path
root=Path("plans/rows/X389/evidence-review/change")
for name in sys.argv[2:]:
 print(name,flush=True)
 try:exec(compile((root/(name+'.py')).read_text(),name,'exec'),{})
 except Exception:traceback.print_exc()
