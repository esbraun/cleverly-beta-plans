from cleverly import _inference_status as s,_longitudinal_floors as f
from cleverly.inference.cluster import effective_clusters,unmeasured_estimand_status
from tests.studies import thin_node_supplement as d,thin_node_supplement_properties as p
from tests.studies import canonical_thin_node_supplement as c
import numpy as np
from collections import Counter
e=[effective_clusters(np.arange(n)) for n in (39,40)]
print(len(f.UNMEASURED_ENTRIES),len(s.UNMEASURED_LONGITUDINAL_ENTRIES))
for fam,design,k in s.UNMEASURED_LONGITUDINAL_ENTRIES:
    x,b,r=s.estimand_interval_floor(fam,k,longitudinal=True,design=design)
    assert (x,b)==(40,'unmeasured_estimand_plugin')
    assert [unmeasured_estimand_status('influence_curve',item,longitudinal=True,floor=x,below=b) for item in e]==[b,'influence_curve']
print(Counter(k for (_,_,k) in s.UNMEASURED_LONGITUDINAL_ENTRIES if k.startswith('msm')))
print([(fam,k,v) for (fam,z,k),v in s.LONGITUDINAL_ESTIMAND_FLOORS.items() if v<40 and not k.startswith("msm")])
q=p.payloads()
assert Counter(q)==Counter(x for i in range(1,8) for x in p.shard_payloads((i,7)))
seeds=[d.seed_of(a,n,i) for n,i,_,a in q+p.payloads(10)]
seeds += [d.seed_of("x353-pilot",n,i) for n in d.CELLS for i in range(1000)]
seeds += [c.replicate_seed(c.STUDY,"primary",i) for i in range(2400)]
print(len(q),len(seeds),len(set(seeds)))
for x in d.CELLS.values():
    for h in d.HORIZONS:
        y=0
        for j,w in enumerate(x.share or (1.,1.)):
            for a,mass in [(0,(1-w)/2),(1,w/2)]:
                for i in range(h):
                    v=x.hazard[i][j] if a else .1
                    y+=mass*v
                    mass*=1-v
        assert np.isclose(y,d.truth(x,h))
    print(x.name,round(d.truth(x,x.horizon),6))
class Spy(d.LogisticRegression):
    def fit(self,X,y,*a,**kw):
        if len(X)>1500: print(X.shape,len(np.unique(X,axis=0)))
        return super().fit(X,y,*a,**kw)
d.logistic=lambda:Spy(C=1e6,max_iter=3000)
x=d.CELLS['unequal']
d.fit(x,d.draw(x,np.random.default_rng(778)))
