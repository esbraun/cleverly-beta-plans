import time,traceback,contextlib,pathlib
from common import *
p=pathlib.Path("scratch")
for i in range(1800):
 if (p/'job').exists():
  name=(p/'job').read_text().strip()
  (p/'job').unlink()
  if name=='stop':break
  with open(p/(name+'.out'),'w') as f, contextlib.redirect_stdout(f):
   try:exec((p/(name+'.py')).read_text(),{})
   except:traceback.print_exc(file=f)
   print('done')
 time.sleep(1)
