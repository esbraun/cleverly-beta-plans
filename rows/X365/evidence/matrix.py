from tests.unit import test_cumulative_bound_omission as t, test_event_free_node as e
from cleverly.exceptions import CapabilityError
import numpy as np
def run(route,k):
    groups=25
    if k=='T':
        frame=t.group_law(1500)
    else:
        n,seed=600,1
        rng = np.random.default_rng(seed)
        w = rng.integers(0, 2, n)
        a = rng.binomial(1, 0.5, n)
        time = rng.integers(1, 5, n).astype(float)
        event = rng.binomial(1, 0.6, n)
        event[(a == 0) & (time <= 2)] = 0
        frame = pd.DataFrame({"time": time, "event": event, "A": a, "W": w})
    group = np.arange(len(frame)) % groups
    options: dict[str, Any] = {"cluster_variance": "jackknife"}
    if route == "jackknife":
        frame["id"] = group
        columns: dict[str, Any] = {"id": "id"}
    else:
        names = tuple(f"jk{g}" for g in range(groups))
        for g, name in enumerate(names):
            frame[name] = np.where(group == g, 0.0, groups / (groups - 1))
        frame["wt"] = 1.0
        design = ReplicateDesign(columns=names, type="JK1")
        columns, options = {"replicates": design, "weights": "wt"}, {"replicate_variance": "refit"}
    if k=='T':
        data=t.LongitudinalData.from_frame(frame, **t.GROUP_COLUMNS, **columns)
        est=t.LTMLE({'always':1,'never':0}, reference='never',g_bounds=(.2,1.),outcome_learner=t.LogisticRegression(),treatment_learner=t.LogisticRegression(),pseudo_learner=t.LinearRegression(),random_state=0,n_folds=1,simultaneous=False,restricted_horizons=[2],**options)
    else:
        data=t.LongitudinalData.from_time_to_event(frame,time='time',event='event',treatment='A',baseline=['W'],grid=[1,2,3,4],**columns)
        est=e._estimator(n_folds=1,simultaneous=False,restricted_horizons=[4],isotonic=k=='C',**options)
    r=t._quiet(lambda:est.fit(data))
    risks=[x for x in r.estimates if x.startswith('risk_regimen')]
    print(route,k,[(x,r[x].inference) for x in risks])
    def show(x,v):
        try:ci=v.ci
        except CapabilityError: ci='withheld'
        print(x,v.inference,ci,v.plugin_std_error)
        if isinstance(x,list) or 'control @' in x or 'never @' in x: assert not v.supplies_inference and v.inference==kstatus and ci=='withheld' and np.isfinite(v.plugin_std_error)
    for x in r.estimates:
        if 'rmst' in x:show(x,r[x])
    pair=[next(x for x in risks if r[x].inference==kstatus) ,next(x for x in risks if r[x].supplies_inference)]
    show(pair,r.contrast(lambda p:p[0]-p[1],pair))
from typing import Any
import pandas as pd
ReplicateDesign=t.ReplicateDesign
for k,kstatus in zip('COT',['constant_node_plugin','out_of_range_plugin',t.TRUNCATED]):
    for route in ['jackknife','refit']:
        run(route,k)

