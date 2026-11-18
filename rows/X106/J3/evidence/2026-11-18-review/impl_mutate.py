"""Apply one textual mutation to a copied src tree, run the given tests, restore.

usage: impl_mutate.py <arm> <relative file> <old> <new> <test> [<test> ...]
"""

import os
import subprocess
import sys
from pathlib import Path

arm, rel, old, new, *tests = sys.argv[1:]
root = Path("/tmp/claude-0/j3/review/impl_mut") / arm / "src"
path = root / rel
text = path.read_text()
assert text.count(old) == 1, f"mutation anchor found {text.count(old)} times"
path.write_text(text.replace(old, new))
try:
    env = {
        **os.environ,
        "PYTHONPATH": str(root),
        "OMP_NUM_THREADS": "1",
        "OPENBLAS_NUM_THREADS": "1",
        "PYTHONDONTWRITEBYTECODE": "1",
    }
    proc = subprocess.run(
        ["/home/user/cleverly-tmle/.venv/bin/python", "-m", "pytest", "-q", "-x",
         "-p", "no:cacheprovider", "-W", "ignore", *tests],
        cwd=str(root.parent), env=env, capture_output=True, text=True, timeout=1200,
    )
    tail = (proc.stdout + proc.stderr).strip().splitlines()[-1:]
    failed = [ln for ln in proc.stdout.splitlines() if ln.startswith("FAILED")]
    print("KILLED" if proc.returncode else "SURVIVED", tail, failed[:3])
finally:
    path.write_text(text)
