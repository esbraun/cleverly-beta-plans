import numpy as np
from tests.studies import thin_node_supplement as d
from cleverly._support import experimental_for
from cleverly.estimators.serialize import dumps,loads
c=d.CELLS['swapped']
r=d.fit(c,d.draw(c,np.random.default_rng(4)))
n=d.level_name(1)
a=r[n]
print(a.support.row,a.support.evidence,a.supplies_inference,
      a.node.node_variance>a.node.decision_variance)
print(a.support.label,r.repeats[0].estimates[n].support.label,
      loads(dumps(r))[n].support.label)
if a.node and a.support.row.startswith("G62."):
    print(experimental_for(a.support,"The study excluded held cells.").label)
