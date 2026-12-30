from tests.studies import boundary_node_ltmle as B
import math, numpy as np
z={k:[] for k in B.ESTIMANDS}
for i in range(100):
 frame,truth=B.draw_scenario(B.SCENARIO,200,i)
 fit=B.fit(frame,B.CELL_BY_NAME[B.SCENARIO])
 for k in z:
  e=fit.estimates[k]
  v=e.node
  now=e.plugin_std_error
  former=now if v is None else math.sqrt(now**2-v.node_variance+v.decision_variance)
  z[k].append([v is not None,now,former])
for k,rows in z.items():
 flag,s,o=np.array(rows).T
 print(k,len(s),int(sum(flag)),int(sum(s>o+1e-12)),s.mean()/o.mean(),max(s/o))
