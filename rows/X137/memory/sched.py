"""sched.py CODE OUT: run every memory cell in fresh processes, at most 4 at once and 12 GB in all.
CODE is a cleverly-tmle worktree at the measured commit; OUT the scratch folder of the records.
Resumes: a cell whose record exists is skipped."""
import json, os, subprocess, sys, time, tempfile
CODE, OUT = sys.argv[1], sys.argv[2]
HERE = os.path.dirname(os.path.abspath(__file__)); PY = sys.executable
ENV = dict(os.environ, PYTHONPATH=CODE + "/src:" + CODE, **{k: "1" for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS")})
jobs = []
D = CODE + "/tests/diagnostics/x141_p3_memory/"
sys.path[:0] = [CODE + "/src", CODE]
from tests.diagnostics.x141_p3_memory import blip_cases, structural_cases
for kind, mod in (("structural", structural_cases), ("blip", blip_cases)):
    todo = {}
    for line in open(D + kind + ".jsonl"):
        r = json.loads(line); todo[(r["cell"], r["mode"])] = (r["whole"] + (r["children"] or 0), r["wall"])
    for c in mod.HELD:
        for mode in ("traced", "resident"): todo[(c, mode)] = (10e9 if "400000" in c and kind == "blip" else 5e9 if kind == "blip" else 1e9, 900)
    for (cell, mode), (size, wall) in todo.items():
        out = f"{OUT}/{kind}/{mode}"; flag = [] if mode == "traced" else ["--" + mode]
        jobs.append(dict(name=f"{kind}/{mode}/{cell}", out=f"{out}/{cell}.json", size=size, wall=wall, alone=mode == "tree",
                         cmd=[PY, "-m", f"tests.diagnostics.x141_p3_memory.{kind}_run", cell, "--out", out, *flag]))
SKIP = {"id", "mode", "n", "jobs", "cost", "set", "file", "bytes"}
for c in json.load(open(HERE + "/glm/cells-refit.json")):
    case = {k: v for k, v in c.items() if k not in SKIP}; os.makedirs(f"{OUT}/glm", exist_ok=True)
    raw = f"{OUT}/glm/{c['id']}.raw"
    if c["mode"] == "traced":
        spec = f"{OUT}/glm/{c['id']}.case"; json.dump([dict(case, n_jobs=c["jobs"])], open(spec, "w")); args = ["traced", str(c["n"]), raw, "@" + spec]
    else: args = ["rss", raw, json.dumps(case, sort_keys=True), str(c["n"]), str(c["jobs"])]
    jobs.append(dict(name="glm/" + c["id"], out=f"{OUT}/glm/{c['id']}.json", size=c["bytes"], wall=c["cost"], alone=False, raw=raw, cell=c, cmd=[PY, HERE + "/glm/child.py", *args]))
# SCALE shrinks the reserved bytes, which were read before part A; SKIP_CELLS leaves out cells run elsewhere.
for j in jobs: j["size"] *= float(os.environ.get("SCALE", 1)) if j["name"].startswith("glm/") else 1
jobs = [j for j in jobs if not os.path.exists(j["out"]) and j["name"] not in os.environ.get("SKIP_CELLS", "").split(",")]; jobs.sort(key=lambda j: -j["wall"])
print(len(jobs), "cells", flush=True); os.makedirs(OUT + "/log", exist_ok=True)
head = subprocess.run(["git", "-C", CODE, "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
live = []
while jobs or live:
    for j in list(live):
        code = j["p"].poll()
        if code is None: continue
        live.remove(j); ok = code == 0
        if ok and "raw" in j:
            row = json.loads(open(j["raw"]).read().strip().splitlines()[-1]); ok = row.get("status") == "ok"
            if ok:
                row.update(id=j["cell"]["id"], set=j["cell"]["set"], mode=j["cell"]["mode"], file=j["cell"]["file"], threads=1, commit=head)
                open(j["out"], "w").write(json.dumps(row) + "\n")
        print("ok" if ok else "FAILED", j["name"], round(time.time() - j["t"]), "s", flush=True)
    used = sum(max(j["size"], 2e8) * 1.1 + 3e8 for j in live)
    for j in list(jobs):
        if len(live) >= 4: break
        need = max(j["size"], 2e8) * 1.1 + 3e8
        if live and used + need > float(os.environ.get("ROOM", 12.5e9)): continue
        if os.environ.get("ONLY", "") not in j["name"]: jobs.remove(j); continue
        if "raw" in j and os.path.exists(j["raw"]): os.remove(j["raw"])
        j["t"] = time.time(); j["p"] = subprocess.Popen(j["cmd"], env=ENV, cwd=CODE, stdout=open(f"{OUT}/log/{j['name'].replace('/', '_')}.log", "w"), stderr=subprocess.STDOUT)
        live.append(j); jobs.remove(j); used += need
    time.sleep(0.5)
print("DONE", flush=True)
