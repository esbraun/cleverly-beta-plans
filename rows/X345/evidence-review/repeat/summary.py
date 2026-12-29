import json
from pathlib import Path
from collections import Counter
d=json.load(open("scratch/reg.json"))
for name in ['full','other']:
 lines=[x.split() for x in Path("scratch/"+name+".txt").read_text().splitlines() if not x.startswith("MISS")]
 keys={(x[0],x[1]):int(x[4]) for x in lines}
 print(name,len(set(k for k,s in keys)),len(keys),sum(keys.values()),len(lines),sum(int(x[7]) for x in lines))
 print("top",sorted(((float(x[6])*int(x[3]),x[0],x[1],x[2]) for x in lines),reverse=True)[:4])
rows={}
for name in ["long","more"]:
 for x in Path("scratch/"+name+".txt").read_text().splitlines():
  if not x.startswith("["):continue
  try:r=json.loads(x)
  except ValueError:continue
  rows[str(r[:4])]=r
for phase in ["primary","properties"]:
 a=[r for r in rows.values() if r[1]==phase]
 print(phase,len(set(r[0] for r in a)),len(a),len(set(str(r[:3]) for r in a)),sum(r[-1] for r in a))
 print("absent",[k for k,v in d.items() if v["kind"]==0 and k not in {r[0] for r in a}])
 b=[r for r in a if r[3][-1]!="binomial"]
 print('cost',len(b),sorted(b,key=lambda x:-x[7]*x[4])[:3],sum(r[-1] for r in b))
 print('binary',sorted([r for r in a if r not in b],key=lambda x:-x[7]*x[4])[:3])
print(Counter(r[3][-1] for r in rows.values()))
