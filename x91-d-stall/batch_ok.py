import sys, warnings, time, json; warnings.simplefilter('ignore'); sys.path.insert(0, '.'); sys.path.insert(0, '/tmp/claude-0/sep')
import pandas as pd, numpy as np
import proto; proto.install()
from tests.studies import separable_effects as s
c = pd.read_csv('tests/canonical/separable_effects/convergence.csv')
rep = pd.read_parquet('tests/canonical/separable_effects/replicates.parquet')
ok = c.loc[(c.converged == 1) & (c.scenario == 'cross_fitted'), 'replicate'].tolist()[:60]
part, parts = int(sys.argv[1]), int(sys.argv[2])
for r in ok[part::parts]:
    frame, truth = s.draw_scenario('cross_fitted', s.STUDY.n, r)
    res = s.fit(frame, 'cross_fitted')
    old = rep[(rep.scenario == 'cross_fitted') & (rep.replicate == r)].set_index('estimand')
    d = max(abs(float(res[n].psi) - old.loc[n, 'estimate']) / float(res[n].std_error) for n in s.ESTIMANDS['cross_fitted'])
    print(json.dumps(dict(rep=r, conv=s.convergence(res)[0], walk=proto.STATS['walk'], phase2=proto.STATS.get('iterative'), maxmove_se=d)), flush=True)
