import json,collections,math
for study,n in [('428',1360),('426',3840)]:
 counts=collections.defaultdict(lambda:[0,0,0])
 a,b=[list(map(json.loads,open(p+study))) for p in ['old','new']]
 assert len(a)==len(b)==n
 print('study cell law output equal moved unavailable')
 for x,y in zip(a,b):
  assert x[:4]==y[:4]
  for k,(u,v) in enumerate(zip(x[4:-1],y[4:-1])):
   key=(study,x[0],x[1],x[3],['lo','hi','control_lo','control_hi'][k])
   eq=abs(u-v)<=1e-12
   na=math.isnan(u) and math.isnan(v)
   counts[key][0 if eq else 2 if na else 1]+=1
   if not (eq or na):print('MOVE',x,y)
 for key,c in counts.items():print(*key,*c)
 print(study,'total',*[sum(r) for r in zip(*counts.values())])
