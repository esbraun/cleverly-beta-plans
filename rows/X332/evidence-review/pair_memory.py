"""M3: peak memory of the rules without each pair, up to the end of the support check."""
import tracemalloc
from small_fits import *
from cleverly.interventions import _rule_learners as R
class Stop(Exception): pass
def stop(*a, **k): raise Stop
R.fit_fold_rule_original = R.fit_fold_rule
orig = R.rule_learner_pairs
def measured(*a, **k):
    keep = R.fit_fold_rule; R.fit_fold_rule = stop
    tracemalloc.start()
    try: orig(*a, **k)
    except Stop: pass
    finally:
        global peak; peak = tracemalloc.get_traced_memory()[1]; tracemalloc.stop(); R.fit_fold_rule = keep
    raise Stop
import cleverly.interventions.learned as M
M.rule_learner_pairs = measured
for n, V in ((20_000, 10), (100_000, 10), (100_000, 20), (100_000, 50)):
    d = frame(n, 0, False)
    try: run(d, "blip", V)
    except Stop: print(n, V, f"peak {peak/1e6:.0f} MB; stored rules {n*V/1e6:.1f} MB", flush=True)
