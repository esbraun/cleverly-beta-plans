import importlib,sys,time,json
m=importlib.import_module('tests.studies.'+sys.argv[1])
start=time.monotonic()
for j,c in enumerate(m.cells):
 for i in range(40):
  for r in m.one(j,i,True):
   mar=sys.argv[1]=='mar_hidden'
   print(json.dumps([j,str(c),i,m.keys[r[2]] if mar else r[2],*r[5:7],*(r[13:15] if mar else []),str(r[10:13] if mar else r[-1])]))
 print(j,time.monotonic()-start,file=sys.stderr,flush=True)
