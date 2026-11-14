"""Fix-9 scratch: time one primary replicate per scenario of each regenerated study (shipped or patched)."""
import importlib, json, os, sys, time, warnings
sys.path.insert(0, "/home/user/cleverly-tmle")
sys.path.insert(0, "/tmp/claude-0/fix9-plan")
if os.environ.get("FIX9_PATCH"):
    import patch; patch.apply()
name = sys.argv[1]
mod = importlib.import_module(f"tests.studies.{name}")
scen = list(getattr(mod.STUDY, "scenarios", None) or [mod.SCENARIO])
for s in scen:
    key = (s, 0, int(mod.STUDY.n))
    t0 = time.time()
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        drawn = mod._draw(key)
        mod._replicate(key, drawn)
    print(json.dumps(dict(study=name, scenario=s, n=key[2], patched=bool(os.environ.get("FIX9_PATCH")),
                          sec=round(time.time() - t0, 2))), flush=True)
