import json,sys,math,itertools,collections
def read(f):
 return [json.loads(x) for x in open('scratch/'+f)]
def metrics(a,b):
 assert all(a[k]==b[k] for k in ('i','n','K','declared','static','wt','full','seen'))
 reps=[];der=[]; scaled=[];anys=[]; lab=0
 for t in ('causes','any'):
  assert isinstance(a[t],dict) and a[t].keys()==b[t].keys()
  for k,x in a[t].items():
   y=b[t][k]
   if x is None: assert y is None; continue
   if k=='table': continue
   assert x[0]!='error' and y[0]!='error',(a['i'],k,x,y)
   d=max(abs(x[j]-y[j]) for j in [0,1])
   assert math.isfinite(d)
   if 'regimen[' in k:
    lab+=int(x[2:]!=y[2:])
    scaled.append(d/(x[1] or 1))
    if t=='causes': reps.append(d)
    else: anys.append(d/(x[1] or 1))
   elif t=='causes':der.append(d)
 return max(reps),max(der),max(reps+der),max(scaled),max(anys),lab
files=sys.argv[1:]
data={f:read(f) for f in files}
for f,g in itertools.combinations(files,2):
 pairs=list(zip(data[f],data[g]))
 m=[metrics(a,b) for a,b in pairs]
 if not m: continue
 print(f,g,len(m),'rep der old SE anySE label',[(sum(v>1e-9 for v in x),float('%.6g'%max(x))) for x in zip(*m)])
 print([(a['i'],a['causes converged'],b['causes converged'],a['full'],a['wt'],'%.4g'%x[3]) for (a,b),x in zip(pairs,m) if x[3]>1e-9])
 for h in files:
  if h in [f,g]:continue
  calm=[metrics(a,c)[3] for (a,b),x,c in zip(pairs,m,data[h]) if x[3]<=1e-9]
  print('third',h,sum(y>1e-9 for y in calm),len(calm))
