import sys, warnings, time, json; warnings.simplefilter('ignore'); sys.path.insert(0, '.'); sys.path.insert(0, '/tmp/claude-0/sep')
import pandas as pd, numpy as np
import proto; proto.install()
from tests.studies import separable_effects as s
c = pd.read_csv('tests/canonical/separable_effects/convergence.csv')
rep = pd.read_parquet('tests/canonical/separable_effects/replicates.parquet')
bad = c.loc[(c.converged == 0) & (c.scenario == 'cross_fitted'), 'replicate'].tolist()
part, parts = int(sys.argv[1]), int(sys.argv[2])
out = open(f'/tmp/claude-0/sep/batch_study_{part}.jsonl', 'w')
for r in bad[part::parts]:
    t = time.time(); frame, truth = s.draw_scenario('cross_fitted', s.STUDY.n, r)
    res = s.fit(frame, 'cross_fitted')
    conv = s.convergence(res)
    old = rep[(rep.scenario == 'cross_fitted') & (rep.replicate == r)].set_index('estimand')
    rows = {}
    for name in s.ESTIMANDS['cross_fitted']:
        e = res[name]; lo, hi = e.ci
        rows[name] = dict(new=float(e.psi), se=float(e.std_error), old=float(old.loc[name, 'estimate']), truth=float(truth[name]), cov=int(lo <= truth[name] <= hi))
    out.write(json.dumps(dict(rep=r, conv=conv, stats={k: list(v) if isinstance(v, tuple) else v for k, v in proto.STATS.items()}, rows=rows, sec=time.time()-t)) + '\n'); out.flush()
