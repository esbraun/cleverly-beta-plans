"""B3 S6 configuration witness. No data draw, cell, learner fit or study replay."""
from pathlib import Path
import hashlib
import json
import subprocess
import sys

root = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("/workspace/cleverly-tmle")
pin = "e42b72ba6b8aea7dde178f4c02ab8eb85654a62e"


def git(*args):
    return subprocess.check_output(["git", "-C", str(root), *args])


assert git("rev-parse", "HEAD").decode().strip() == pin
m = json.loads(git("show", pin + ":tests/canonical/adaptive_tmle_selective/manifest.json"))
run = m["generated_with"]["subject"]["cleverly_commit"]
for filename in ("adaptive_tmle_selective.py", "adaptive_tmle_trial.py", "_atmle_laws.py"):
    path = "tests/studies/" + filename
    content = git("show", run + ":" + path)
    assert hashlib.sha256(content).hexdigest() == m["study_module_sha256"][path]
    assert content.splitlines()[:805] == git("show", pin + ":" + path).splitlines()[:805]
solver = ":src/cleverly/learners/super_learner.py"
for rev in (run, pin):
    text = git("show", rev + solver).decode()
    assert 'meta_learner: MetaLearner = "auto"' in text
    assert 'method = "nnloglik" if task == "classification" else "cc_ls"' in text
print("Verified study sources and regression dispatch at run", run, "and audit pin")

sys.path[:0] = [str(root), str(root / "src")]
import numpy as np
from tests.studies import _atmle_laws as laws

np.random.seed(19)
model = laws.flexible_learners(laws.selective_law(), seed=19)["outcome"]
print("Expected per manifest: NNLS. Observed configuration:", model.task, model.meta_learner)
z, y = np.eye(3), np.array([0.8, 0.5, 0.2])
risk = np.mean((z - y[:, None]) ** 2, axis=0)


def combine():
    return model._combine(z, y, np.ones(3), risk, model.task)


actual = combine()
print("Configured", actual)
for method in ("cc_ls", "nnls"):
    model.set_params(meta_learner=method)
    w = combine()
    print(method, w, "matches configured", np.allclose(w, actual))
    assert bool(np.allclose(w, actual)) == (method == "cc_ls")
