"""Third batch (resumed review): a working version of batch-1 mutation [13]. Apply one source mutation at a time to a scratch copy of the branch and run the X58b1 tests.

Usage: python mutate3.py <scratch-root>.  Each mutation is (id, file, old, new); the file is
restored after each run.  A mutation is "killed" when at least one selected test fails.
"""
import subprocess, sys, pathlib, os

ROOT = pathlib.Path(sys.argv[1])
PY = "/home/claude/cleverly-tmle/.venv/bin/python"
STACK = "src/cleverly/estimators/_oat_stack.py"
CT = "src/cleverly/estimators/ctmle.py"
TM = "src/cleverly/estimators/tmle.py"
INF = "src/cleverly/inference/influence.py"
TESTS = ["tests/unit/test_oat_crossfit_stack.py", "tests/unit/test_oat_repeated_stack.py",
         "tests/unit/test_oat_per_arm_crossfit_support.py", "tests/unit/test_oat_stack.py",
         "tests/unit/test_oat_per_arm_support.py"]

M = [
 ("[28] per-draw record restamped after the median (replaces batch-1 [13], which was a no-op)", TM,
  "        estimates = median_estimates(per_repeat)\n        cv_detail",
  "        estimates = median_estimates(per_repeat)\n        repeats = [__import__('dataclasses').replace(r, inference={k: __import__('dataclasses').replace(v, status=estimates[k].inference) if k in estimates else v for k, v in r.inference.items()}) for r in repeats]\n        cv_detail"),
]

only = set(sys.argv[2:])
env = dict(os.environ, PYTHONPATH=f"{ROOT}/src:{ROOT}")
for i, (name, rel, old, new) in enumerate(M):
    if only and str(i) not in only:
        continue
    path = ROOT / rel
    src = path.read_text()
    if src.count(old) != 1:
        print(f"[{i}] {name}: PATTERN COUNT {src.count(old)} -- skipped", flush=True)
        continue
    path.write_text(src.replace(old, new))
    try:
        r = subprocess.run([PY, "-m", "pytest", "-q", "-x", "-n", "4", "--dist", "loadgroup", "-p", "no:cacheprovider", *TESTS],
                           cwd=ROOT, env=env, capture_output=True, text=True, timeout=900)
        tail = [l for l in r.stdout.splitlines() if l.startswith("FAILED") or " passed" in l or " failed" in l or "error" in l.lower()][:4]
        status = "KILLED" if r.returncode != 0 else "SURVIVED"
        print(f"{status}: {name}\n    " + "\n    ".join(tail), flush=True)
    finally:
        path.write_text(src)
