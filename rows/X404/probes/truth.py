"""Exact empirical law, randomized halves, no censoring or covariates."""
from check import replace, np
from cleverly.inference import make_estimate
from cleverly.inference.results import linear_functional

arms = {}
for arm, events in enumerate((10, 5)):
    ic = np.zeros(40)
    ic[20*arm:20*(arm+1)] = 2*((np.arange(20) < events)-events/20)
    arms[arm] = replace(make_estimate(str(arm), events/20, ic, n=40,
                                     scale="level", rule_widened=False),
                        bounds=(0., 1.))

def diff(d):
    return linear_functional(arms, {1: -d, 0: d}, n=40, name="gain", scale="difference",
                             support_kind="restricted_mean_difference", own_target=True)

z = diff(1)
target = 7*np.array(z.plugin_interval)
old = diff(7)
print(z.psi, z.interval_scale, old.interval_scale, target, old.plugin_interval)
print(max(abs(target-old.plugin_interval)), max(abs(target-7*np.array(diff(1).plugin_interval))))
assert z.psi == .25 and old.psi == 1.75
assert np.allclose(z.influence_curve, arms[0].influence_curve-arms[1].influence_curve)
