"""Expand coordinates without instantiating a random generator."""
from tests.studies import x441 as s
from collections import Counter
p=s.plan(False)
assert len(p.tasks)==88000
assert len(p.spec['outputs'])==736000
assert Counter(dict(p.rules).values())=={'report':55,'delivered_floor':5,'worst_upper':1}
print('tasks',len(p.tasks),'children',len(p.spec['outputs']))
for i in range(1,9):
    tasks=p.keys((i,8))
    print(i,len(tasks),len(p.checkpoints((i,8))),sum(len(t.outputs) for t in tasks))
    assert all(s.shards.decode(t.request)['coordinates']==[441725681,int(t.cell)+1,t.replicate,441,2] and 1+t.replicate//100%8==i for t in tasks)
print(dict((k,v) for k,v in p.rules if v!='report'))
