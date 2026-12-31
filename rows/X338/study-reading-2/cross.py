from common import *
from threadpoolctl import threadpool_info
print([(lib.get("architecture"),lib["num_threads"]) for lib in threadpool_info()])
print('digest',p._code())
d=Path('scratch/cross')
(d/'blocks').mkdir(parents=True,exist_ok=True)
for key in ('C8','I8','C9','S4','O','C4'):
 x=t._rows(key,50,1).assign(detail='{}')
 with patch.object(s,'pair',lambda k,i,phase:i),patch.object(s,'arm_rows',lambda i,sec:x[x.replicate==i].to_dict('records')):
  b=(key,0,50)
  p._fit(b,d)
  y,f=p.read(d,[b])
  print(key,float(y.truth[0]),len(s.pairs(y,key)),len(f))
