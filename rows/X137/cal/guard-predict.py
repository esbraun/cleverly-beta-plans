"""Guard prediction for each ladder cell (no fit: check_fit is wrapped and the call stops there)."""
import sys, os, json
if os.environ.get("X137_SRC"): sys.path.insert(0, os.environ["X137_SRC"])
sys.path.insert(0, "/home/user/cleverly-beta-plans/external-review/library-audit-2026-12-06")
from harness import data as hd
from harness.learners import l0
import cleverly
from cleverly.longitudinal import _memory_guard as G
class Stop(Exception): pass
seen = {}
real = G.check_fit
def spy(*a, **k):
    pred = real(*a, **k)
    seen["p"] = pred
    raise Stop
G.check_fit = spy
out = []
for spec in json.loads(sys.argv[1]):
    n, p, model, pooled, cf = spec
    frame, truth = hd.make("discrete_survival", n=n, p=p, categorical="codes", n_truth=1000)
    grid = tuple(range(1, int(frame["T"].max()) + 1))
    design = cleverly.TimeToEvent(time="T", event="E", treatment="A", baseline=tuple(truth.design["baseline"]), grid=grid)
    est = cleverly.RegimeContrast({"arm1": 1, "arm0": 0}, reference="arm0", horizons=(5, 10, 15, 20))
    kw = dict(treatment_learner=l0("classification"), censoring_learner=l0("classification"),
              outcome_learner=l0("classification"), random_state=0, cross_fit=cf, max_memory_bytes=10**15)
    kw.update(survival_model="hazard", targeting="one_step") if model == "hazard" else kw.update(pseudo_learner=l0("regression"))
    if pooled: kw["hazard_pooling"] = "pooled"
    seen.clear()
    try:
        cleverly.CausalStudy(frame, design=design).estimate(est, **kw)
    except Stop:
        pass
    except Exception as exc:
        print("ERR", spec, type(exc).__name__, str(exc)[:200]); continue
    pr = seen.get("p")
    out.append(dict(spec=spec, predicted=pr.predicted, draw=pr.draw, pooled=pr.pooled, design_bytes=8 * n * (p + 1)))
    print(spec, "predicted GB %.2f draw %.2f pooled %.2f" % (pr.predicted / 1e9, pr.draw / 1e9, pr.pooled / 1e9), flush=True)
json.dump(out, open(os.environ.get("X137_OUT", "/tmp/x137/pred/out.json"), "w"), indent=1)
