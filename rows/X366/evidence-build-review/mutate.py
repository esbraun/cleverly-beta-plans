"""Mutations of the reviewer: each names the text it replaces and says whether the row's tests notice.

Run from the root of a scratch worktree of the build; the files are restored after each run.
"""
import subprocess, sys, os
from pathlib import Path
T, B, C, R = (Path("src/cleverly") / p for p in ("estimators/tmle.py", "inference/bootstrap.py", "estimators/ctmle.py", "inference/results.py"))
M = [
 ("R3 in retarget only under cv_evaluation", T, "        self._refuse_folds_without_a_value(data, requested, (nuisance.folds,))\n", "        if self.cv_evaluation:\n            self._refuse_folds_without_a_value(data, requested, (nuisance.folds,))\n"),
 ("rounded arm not named", T, "if share <= 0.0 or (rounded and share < 1.0)", "if share <= 0.0"),
 ("R3 blind to an arm beside a weightless fold", T, "                if index in without:\n                    continue\n", "                if without:\n                    continue\n"),
 ("R1 before the strata refusal", T, "            refuse_empty_stratum_folds(data, folds)\n        self._refuse_folds", "            pass\n        self._refuse_folds"),
 ("R2 averages the other folds", T, "                {}\n                if fold in left_out\n                else self._fold_estimates(", "                self._fold_estimates("),
 ("weightless counted out of n_failed", B, "    n_failed = len(outcomes) - len(successes)\n", "    n_failed = sum(row is None for row in outcomes)\n"),
 ("R4 for oat too", C, "        if is_selector_strategy(self.strategy):\n            empty:", "        if True:\n            empty:"),
]
for name, path, old, new in M:
    s = path.read_text(); assert s.count(old) == 1, (name, s.count(old))
    path.write_text(s.replace(old, new))
    try: out = subprocess.run([sys.executable, "-m", "pytest", "-q", "-x", "-n", "4", "-p", "no:cacheprovider", "tests/unit/test_weightless_fold.py"], capture_output=True, text=True, env=dict(os.environ, PYTHONPATH=f"{os.getcwd()}/src:{os.getcwd()}")).stdout
    finally: path.write_text(s)
    print("caught  " if " failed" in out else "SURVIVED", name, "|", out.strip().splitlines()[-1][:80], flush=True)
