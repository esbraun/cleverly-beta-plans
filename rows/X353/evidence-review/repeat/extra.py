from pathlib import Path
import warnings,runpy
warnings.simplefilter("ignore")
from tests.studies import canonical_survival_node_bounds as h
d=h.law.draw(2000,1763)
d.loc[(d.time==5)&(d.A==1),'event']=0
for k in [h.MEAN_MODEL,h.HAZARD_MODEL]:
    try:
        r=h._estimator(k,h.declared_bounds(k)).fit(h.law.container(d))
        for n,a in r.estimates.items():
            if '5' in n:print(n,a.support.row,a.support.label,a.node is not None,a.inference)
    except Exception as e:print(type(e).__name__,str(e)[:160])
runpy.run_path(str(Path(__file__).with_name('g63.py')))
