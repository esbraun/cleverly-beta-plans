from grid import *
from collapse import resolved

LTMLE._resolve_tilts = resolved
with warnings.catch_warnings(record=True) as caught:
    warnings.simplefilter("always")
    pair(mixed, step_bound=1e-8, max_iter=1, tol=1e-14)
    print({type(w.message).__name__: str(w.message)[:150] for w in caught})
warnings.simplefilter("ignore")
nodes, kw = case("TP")
pair(lambda t: ((t, nodes[1]), []), v="influence_curve", **kw)
seen.clear()
run(mixed(T)[0])
folds = seen[0].folds
frame = panel().assign(wt=(folds.assignment != 0).astype(float))
nodes, calls = mixed(T)
orig = LTMLE._draws


def freeze(self, data):
    return [(folds, orig(self, data)[0][1])]


LTMLE._draws = freeze
try:
    run(nodes, frame=frame, cols=dict(weights="wt", mechanism_law="target"))
except Exception as e:
    print(type(e).__name__, str(e)[:200], calls)
else:
    raise AssertionError("expected mass refusal")
