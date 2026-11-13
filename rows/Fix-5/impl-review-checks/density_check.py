import warnings, numpy as np
from cleverly.longitudinal import policy_variance as pv
from tests.studies import canonical_mtp_boundaries as study
from tests.studies import mtp_boundaries_common as law
captured = {}
orig = pv.policy_weighted_variance
def spy(data, fits, plans, mechanism, *, seed=None):
    captured['m'] = mechanism; captured['plans'] = plans
    out = orig(data, fits, plans, mechanism, seed=seed)
    captured['matrix'] = out
    return out
import cleverly.longitudinal.estimator as est
est.policy_weighted_variance = spy
frame = law.sample_b(3000, 5)
import cleverly.longitudinal as L
orig_init = L.LTMLE.__init__
def init(self, *a, **k):
    k['variance'] = 'policy_weighted'; orig_init(self, *a, **k)
L.LTMLE.__init__ = init
with warnings.catch_warnings():
    warnings.simplefilter('ignore')
    res = study.fit(frame, 'B', ('natural', 'p4'), outcome='correct', ratio='density')
m = captured['m']
w1, w2 = frame['W1'].to_numpy(), frame['W2'].to_numpy()
a1, l2, a2 = frame['A1'].to_numpy(), frame['L2'].to_numpy(), frame['A2'].to_numpy()
u = law.upper(w2)
plans = captured['plans']
for node, a, mean in ((1, a1, law.mean1(w1, w2)), (2, a2, law.mean2(w1, w2, a1, l2))):
    targets = plans['p4'].carry_targets(node)
    for key, val in m.shifted_ratios['p4'][node].items():
        src, b = key
        tgt = plans[src].carry_targets(node)[b]
        exact = law.node_ratio('p4', node, tgt, mean, u)
        rel = np.median(np.abs(val - exact) / np.maximum(exact, 1e-9))
        print(node, key, 'median rel err', rel, 'mean val', val.mean(), 'mean exact', exact.mean())
    for key, val in m.shifted_ratios['natural'][node].items():
        print('natural', node, key, np.ptp(val), val.mean())
print('matrix*n', captured['matrix'] * 3000)
for n_, e in res.estimates.items():
    print(n_, e.variance_source, e.policy.influence_variance*3000, e.policy.policy_variance*3000)
