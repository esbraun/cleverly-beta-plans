"""Run inside tmle, with an unused temporary directory as argument."""
import sys
import numpy as np
from pathlib import Path
import cleverly
from dataclasses import replace
from typing import Any
from cleverly._typing import EstimandName

def _ratio_witnesses(tmp_path: Path) -> Any:
    import pandas as pd
    from sklearn.dummy import DummyClassifier
    import cleverly
    from cleverly.estimators import TMLE

    x=np.arange(800)
    a=x%2
    data=pd.DataFrame({"W":x%7, "A":a,"Y":np.where(a==1,x//2>=9,x//2%2)})
    names:tuple[EstimandName,...]=("ey0","ey1","ey_obs","rr","paf")
    model=TMLE(cross_fit=False, simultaneous=False, outcome_learner=DummyClassifier(strategy="prior"),treatment_learner=DummyClassifier(strategy="prior"),estimands=names,random_state=71304987)
    fitted=model.fit(data,outcome="Y",treatment="A",covariates=["W"]).single()
    loaded=cleverly.load(fitted.save(tmp_path/"ratios.joblib"))
    replay,_=model.retarget(loaded.data,loaded.nuisance,estimands=names)
    for stage,report in (("fit",fitted),("loaded",loaded),("retarget",replace(loaded,estimates=replay))):
        yield stage, {"direct":report["rr"],"derived":report.ratio("ey1","ey0"),"reversed":report.ratio("ey0","ey1"),"shared":report.ratio("ey1","ey_obs"),"shared reverse":report.ratio("ey_obs","ey1")}




print(Path(cleverly.__file__).resolve().relative_to(Path.cwd()).as_posix())
root = Path(sys.argv[1])
root.mkdir()
for stage, rows in _ratio_witnesses(root):
    for name,e in rows.items():
        print(stage, name, e.interval_scale, e.ci, e.ci==e.plugin_interval,
              [(m.code,m.count) for m in getattr(e,"cautions",()) if m.name=="thin_data"])
