from pathlib import Path
p=Path(__file__).parent
def read(d,name):return (p/(d+'-'+name+'.txt')).read_text().splitlines()
for name in ['side','parity399','parity426']:
 a,b=read('base',name),read('tmle',name)
 assert len(a)==len(b)
 if name=='side':assert a==b
 else:assert read('driver',name)==b
 print(name,len(b),'BASE lines changed',sum(x!=y for x,y in zip(a,b)))
 for x,y in zip(a,b):
    if x!=y and x.startswith('gamma='):
        changed=[v.split('=')[0] for v,w in zip(x.split(),y.split()) if v!=w]
        print(*x.split()[:2],*changed)
        assert 'estimand=par' not in x and 'estimand=paf' not in x
