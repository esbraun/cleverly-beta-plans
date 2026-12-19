"""Run one page at a time, skip completed checkpoints. From the audit directory."""
import json, os, subprocess, sys
from pathlib import Path

kind, root = sys.argv[1:3]
assert kind in ("source", "wheel")
here = Path(__file__).resolve().parents[1]
target = here / "runs" / "A-1" / kind
target.mkdir(exist_ok=True, parents=True)
probe = here / "probes" / "A" / "pages.py"
prior = here / "runs" / "A" / (kind+".jsonl")
done = set()
for line in prior.read_text(encoding="utf8").splitlines():
    try:
        obj = json.loads(line)
    except ValueError:
        continue
    if "page" in obj: done.add(obj["page"])
count = 68
# Use the unchanged discovery order and index (0..67). Each child loads the chosen venv.
# Persist only trial outcomes and short deviations, not generated tables or images.
for i in range(len(done),count):
    out = target / f"{i:02d}.json"
    if out.exists(): continue
    if "--only" in sys.argv and str(i) not in sys.argv[4:]: continue
    cmd = [sys.executable,"-B",str(probe),root,f"{i}/{count}"]
    env = dict(os.environ)
    print(kind,i,flush=True)
    with subprocess.Popen(cmd,stdout=subprocess.PIPE,stderr=subprocess.PIPE,
                          encoding="utf8",errors="replace",env=env) as child:
        try: stdout,stderr = child.communicate(timeout=3500)
        except subprocess.TimeoutExpired:
            child.kill()
            stdout,stderr = child.communicate()
            stderr += " Page watchdog fired."
    lines=[]
    for ln in stdout.splitlines():
        try: lines.append(json.loads(ln))
        except ValueError: pass
    if not any("total_pages" in l and l["total_pages"]==count for l in lines):
        raise RuntimeError(f"Setup or discovery failed. {stderr[-600:]}")
    result = dict(index=i,events=lines,status=child.returncode,stderr=stderr[-600:])
    tmp = out.with_suffix(".part")
    tmp.write_text(json.dumps(result,indent=2)+"\n",encoding="utf8")
    tmp.replace(out)

