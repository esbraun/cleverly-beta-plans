import numpy as np,pandas as pd
from tests.studies import thin_node_supplement as s
import cleverly.longitudinal.estimator as e
c=s.CELLS["rare"]
x=s.draw(c,np.random.default_rng(150))
fit=s.fit
for _ in range(2):
    result=fit(c,x)
    s.fit=lambda *_:result
    t=pd.DataFrame(s.key_records(c,x)).assign(replicate=0)
    print(list(t[t.arm=="rule"].unseen_status),
          s.read_gate(c,"status","rule",t).passed,
          result.fits["stay @ t=3"].unseen_history.shift>0 and
          result[s.level_name(3)].unseen is None)
    e._judge_unseen_means=lambda *args,**kwargs:args[1]
