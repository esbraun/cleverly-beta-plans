"""Second batch (resumed review). Apply one source mutation at a time to a scratch copy of the branch and run the X58b1 tests.

Usage: python mutate2.py <scratch-root>.  Each mutation is (id, file, old, new); the file is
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
 ("[21] studied fold count dropped (any V inside the cap admitted)", CT,
  "        if folds != _STUDIED_FOLDS:", "        if False:"),
 ("[22] any repeats admitted", CT,
  "        lambda v: v in _STUDIED_REPEATS,", "        lambda v: True,"),
 ("[23] repeated-band preflight ignores the hook", TM,
  "        if self.simultaneous and len(estimands) > 1 and self._builds_default_band(data):",
  "        if self.simultaneous and len(estimands) > 1:"),
 ("[24] stack_from_fit builds the in-sample system for a cross-fitted fit", STACK,
  "        folds=None if folds.is_single else np.asarray(folds.assignment),",
  "        folds=None,"),
 ("[25] eps_a score on fold 0's rows only (not pooled)", STACK,
  "            rows[:, ie] = (indicator * self._own(states, \"clever\") * residual)[:, None]",
  "            rows[:, ie] = (self.held[0] * indicator * self._own(states, \"clever\") * residual)[:, None]"),
 ("[26] DrawInference.curve stores a zeroed curve", CT,
  "                curve=np.array(estimates[name].influence_curve, dtype=float),",
  "                curve=0.0 * np.array(estimates[name].influence_curve, dtype=float),"),
 ("[27] gamma_{a,k} and row state read beta of the next fold", STACK,
  "        beta = theta[self.slices[self.beta_name(k)]]\n        gamma = theta[self.slices[self.gamma_name(j, k)]]",
  "        beta = theta[self.slices[self.beta_name((k + 1) % self.n_folds)]]\n        gamma = theta[self.slices[self.gamma_name(j, k)]]"),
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
