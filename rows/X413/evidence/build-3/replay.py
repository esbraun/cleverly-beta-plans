"""From each worktree, compare the same byte snapshots, resuming at case boundaries."""
import gc
import json
import importlib.util
import sys
import time
from pathlib import Path
from functools import partial

import cleverly

start = time.process_time()
tree = Path.cwd()
assert Path(cleverly.__file__).resolve().is_relative_to(tree / "src")
print(tree.name,Path(cleverly.__file__).resolve().relative_to(tree).as_posix(),flush=True)
spec=importlib.util.spec_from_file_location("replay_module",tree.parent/"tmle/tests/studies/cautions_replay.py")
module=importlib.util.module_from_spec(spec)
sys.modules[spec.name]=module
spec.loader.exec_module(module)
r=vars(module)
r["controls"]()
r["planted_snapshots"]()
kinds=r["KINDS"]
cases=list(kinds)+[f"sample-{i}" for i in range(400)]
def suffix(mode,name):
    return "-identity" if name=="tmle" else ""

mode=sys.argv[1]
if mode in ("grid", "extra"):
    cases=list(kinds) if mode=="grid" else cases[len(kinds):]
    original_capture = r["capture"]
    def measured(call):
        value = original_capture(call)
        if getattr(call, "__name__", "") == "assess":
            print("assessment", k, "error "+value[1] if value and isinstance(value[0], str) else len(value), flush=True)
        return value
    r["capture"] = measured
if mode in ("compare", "additional"):
    for prefix in (("extra",) if mode=="additional" else ("compact","grid")):
        tables=[r["read"](tree.parent/f"scratch/{prefix}-{name}{suffix(prefix,name)}.jsonl") for name in ("base","tmle")]
        a,b=tables
        if not a or not b:
            raise ValueError(prefix)
        diff={k:r["difference"](a.get(k,{}),b.get(k,{})) for k in a.keys()|b.keys()}
        changed=[k for k in diff if diff[k]]
        print(prefix,len(a),len(b),"refusals",sum("refusal" in v for v in b.values()),"assessments",sum("assessment" in v for v in b.values()),"plots",sum("plot" in v for v in b.values()),"changes",len(changed))
        for k in sorted(changed):
            print(k,diff[k][:8])
        assert not changed and (prefix!="compact" or set(b)==set(cases))
    sys.exit()
assert mode in ("compact","grid","extra")
out=tree.parent/f"scratch/{mode}-{tree.name}{suffix(mode,tree.name)}.jsonl"
log=tree.parent/"scratch/readings3identity.jsonl"
done=r["read"](out)
with out.open("a",encoding="utf8",newline="\n") as stream:
    for i,k in enumerate(cases):
        if k in done or (len(sys.argv)>2 and i>=int(sys.argv[2])):
            continue
        if mode=="grid" and len(sys.argv)==2 and time.process_time()-start > 450:
            break
        if mode=="extra" and len(sys.argv)==2 and time.process_time()-start > 210:
            break
        audit=[] if tree.name=="tmle" and mode=="compact" else None
        call=kinds[k].fit if k in kinds else partial(r["random_fit"],int(k.split("-")[1]))
        args=kinds[k].arguments if k in kinds else {}
        value=r["snapshot"](call,args,mode!="compact",audit)
        if audit is not None:
            with log.open("a",encoding="utf8",newline="\n") as f:
                print(json.dumps([k,audit],default=float),file=f)
        print(json.dumps([k,value]),file=stream,flush=True)
        if i%10==0:
            gc.collect()
            print(i,k,round(time.process_time()-start,2),flush=True)
print("finished",len(r["read"](out)),round(time.process_time()-start,2))
