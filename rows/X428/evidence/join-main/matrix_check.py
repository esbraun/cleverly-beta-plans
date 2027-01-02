import json
def read(f):return map(json.loads,open(f))
counts=[0,0,0]
for b,x,j in zip(*map(read,['base.matrix','before.matrix','tmle.matrix']),strict=True):
 assert b[:3]==x[:3]==j[:3]
 assert b[5]==j[5],b[:3]
 for col in (3,4):
  for k,v in j[col].items():
   attr=k.split('/')[-1].split('[')[0] in ('par','paf')
   grouped=j[0] and attr and (col==3 or k.startswith('0.0/'))
   ref=x if grouped else b
   if repr(v)!=repr(ref[col][k]):print('mismatch',j[:3],k,v,ref[col][k])
   counts[col-3]+=1
   counts[2]+=int(grouped)
print('original tilted grouped_original_or_zero',*counts)
