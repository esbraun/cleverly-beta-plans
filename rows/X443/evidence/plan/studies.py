"""Run at the library root. Read only tracked study source and manifest rows."""
import ast,json,subprocess,time
from pathlib import Path
from collections import Counter
start=time.process_time()
tracked=subprocess.check_output(["git","ls-files","tests/studies","tests/canonical"]).decode().splitlines()
mods=[Path(x) for x in tracked if x.startswith("tests/studies/") and x.endswith(".py")]
regs={x:json.loads(Path(x).read_text()) for x in tracked if x.endswith("/manifest.json") and Path(x).is_file()}
owners={}
for x,m in regs.items():
    for name in m.get("study_module_sha256",{}):
        owners.setdefault(name,set()).add(x)
print("tracked modules",len(mods),"available manifests",len(regs),"with module index",sum(bool(m.get("study_module_sha256")) for m in regs.values()))
calls=Counter()
reached=set()
time_modules=set()
for p in mods:
    for node in ast.walk(ast.parse(p.read_text())):
        if not isinstance(node,ast.Call):continue
        name=ast.unparse(node.func).split(".")[-1]
        if any(k.arg=="restricted_horizons" for k in node.keywords):name="restricted_horizons"
        if name not in ("linear_functional","smooth_contrast","contrast","rmst","rmtl","_level_difference","restricted_horizons"):continue
        calls[name]+=1
        if name!="contrast": time_modules.add(p.name)
        print(p,node.lineno,ast.unparse(node)[:165],len(owners.get(str(p),())))
        reached.update(owners.get(str(p),()))
print(calls,"linked manifests",len(reached))
# Review the call list. Only these discrete multi-visit sums or continuous fits have time weights.
expected={"point_survival_properties.py","full_refit_bootstrap_properties.py",
          "continuous_survival_early_interval.py","continuous_survival_functionals.py"}
assert time_modules==expected
assert not (calls["linear_functional"] or calls["smooth_contrast"] or calls["_level_difference"])
assert calls==Counter(contrast=13,rmst=3,restricted_horizons=2)
assert "K = 4" in Path("tests/studies/survival_grid_law.py").read_text()
assert "RMST_HORIZON = grid.K + 1" in Path("tests/studies/full_refit_bootstrap_properties.py").read_text()
print("After call review: 0 identified affected studies. CPU seconds",time.process_time()-start)
