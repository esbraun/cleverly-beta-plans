import sys, time, warnings
warnings.simplefilter("ignore")
which=sys.argv[1]
exec(open('/tmp/claude-0/probe/base_q.py').read())
from cleverly.validation import refute, BoundedAdjustmentOutcome, GaussianAdjustmentOutcome
B=BoundedAdjustmentOutcome(effect=0.5)
s=time.time()
if which=='screen': r=refute(regime_result, estimand=SCREEN, tests=('simulated_outcome','dummy_outcome'), simulated_outcome=B, dummy_outcome=BoundedAdjustmentOutcome(effect=0.0, adjustment_scale=0.0), n_replicates=400)
if which=='nudge': r=refute(incremental_result, estimand="ate_ipsi[double odds vs current odds]", tests=('plasmode',), simulated_outcome=B, n_replicates=400)
if which=='raise': r=refute(shift_result, estimand="ate_policy[+0.5 capped at 5 vs current practice]", tests=('simulated_outcome',), simulated_outcome=GaussianAdjustmentOutcome(effect=0.5), n_replicates=400)
print(which, f'{time.time()-s:.0f}s'); print(r.summary())
