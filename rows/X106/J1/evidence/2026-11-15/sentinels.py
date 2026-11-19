"""Record both arms' sentinels and worktree HEADs (drive.py refuses a run at any other commit). Usage: sentinels.py BASE_ROOT CAND_ROOT PYTHON > sentinels.json"""
import json, os, subprocess, sys
here = os.path.dirname(os.path.abspath(__file__))
out = {}
for arm, root in (("base", sys.argv[1]), ("cand", sys.argv[2])):
    env = dict(os.environ, PYTHONPATH=os.path.join(root, "src"), OMP_NUM_THREADS="1")
    code = ("import sys; sys.argv=['x']; import types, hashlib\n"
            "exec(open(%r).read().split('emit(event=\"stage_start\", stage=\"import\"')[0].split('arm_root, case, n')[0])\n" % os.path.join(here, "child.py"))
    probe = ("import hashlib, types\nfrom cleverly.longitudinal import collaborative\n"
             "def h(c):\n x=hashlib.sha256(c.co_code)\n for k in c.co_consts:\n  x.update(h(k).encode() if isinstance(k, types.CodeType) else repr(k).encode())\n return x.hexdigest()\n"
             "print(h(collaborative._HazardSelector.path.__code__))")
    out[arm] = {"J1": subprocess.run([sys.argv[3], "-c", probe], env=env, capture_output=True, text=True, check=True).stdout.strip(),
                "head": subprocess.run(["git", "-C", root, "rev-parse", "HEAD"], capture_output=True, text=True, check=True).stdout.strip()}
assert out["base"]["J1"] != out["cand"]["J1"]
print(json.dumps(out, indent=1))
