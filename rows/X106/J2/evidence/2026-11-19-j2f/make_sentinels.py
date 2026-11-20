"""Write sentinels-<component>.json: each arm's HEAD and child.py sentinels. Usage: make_sentinels.py COMPONENT BASE CAND"""
import json, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
component, base, cand = sys.argv[1:4]
out = {}
for arm, root in (("base", base), ("cand", cand)):
    env = dict(os.environ, PYTHONPATH=os.path.join(root, "src"))
    proc = subprocess.run(["/home/user/cleverly-tmle/.venv/bin/python", os.path.join(HERE, "child.py"), root, "k_presence", "200"], capture_output=True, text=True, env=env, cwd="/tmp")
    ident = next(json.loads(l) for l in proc.stdout.splitlines() if '"identity"' in l)
    out[arm] = {"head": ident["head"], **ident["sentinels"], "root": root}
json.dump(out, open(os.path.join(HERE, f"sentinels-{component}.json"), "w"), indent=1)
print(json.dumps(out, indent=1))
