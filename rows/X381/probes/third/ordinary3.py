"""One tree's results on seeded ordinary draws, dumped for a paired comparison.  argv: out part"""
import sys, pickle, warnings, numpy as np
warnings.simplefilter("ignore")
from cleverly import effect_curves as ec
from tests.studies import score_assessment as sa
from tests.studies.evidence.seeds import stream_seed
from tests.unit.test_score_silent_cells import frame, assess, pattern
out, part, parts = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
R = {}
def pack(a): return dict(span=a.span, status=a.status, rows=[(c, k, e.psi, e.plugin_std_error, e.inference, e.support.label, bool(e.supplies_inference)) for c, k, e in a.rows()])
def put(key, call):
    try: R[key] = pack(call())
    except Exception as err: R[key] = type(err).__name__ + ": " + str(err)[:80]
for n in (240, 800):                      # small samples: the shape of the draw that a separate fit lost
    for i in range(part, 400 if n == 240 else 160, parts):
        d = frame(pattern(n, 0., 1.), seed=i)
        d = d.assign(S=.15 + .25 * d.W, Z=.08 + .22 * d.W**2 + .02 * d.S)
        for scale in ("difference", "log_ratio"):
            put((f"small{n}", scale, i), lambda: assess(d, scale, cross_fit=True, n_folds=3))
            put((f"single{n}", scale, i), lambda: assess(d.drop(columns="Z"), scale, cross_fit=True, n_folds=3))
held = []
shipped = ec.score_assessment
for g in sa.GROUPS:                       # the registered study's own log-ratio groups
    if g.scale != "log_ratio" or "dr" in g.kind: continue
    for i in range(part, 24, parts):
        d, _ = sa.draw_from_seed(g.label, g.n, stream_seed(sa.STUDY, "se_ratio_pilot", g.label, i))
        ec.score_assessment = lambda *a, **k: held.append(shipped(*a, **k)) or held[-1]
        put((g.label, g.scale, i), lambda: (sa.fit_group(g, d, random_state=i), held[-1])[1])
        ec.score_assessment = shipped
pickle.dump(R, open(f"{out}.{part}", "wb"))
