"""Apply one source mutation at a time to a scratch copy of the branch and run the X58b1 tests.

Usage: python mutate.py <scratch-root>.  Each mutation is (id, file, old, new); the file is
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
 ("held-out score at fold 0's fits (eps/psi rows read fold 0 for every row)", STACK,
  "        if self.n_folds == 1:\n            return per_fold[0]\n        out = np.zeros(self.n)",
  "        if True:\n            return per_fold[0]\n        out = np.zeros(self.n)"),
 ("beta_k score on held-out rows (beta_{v(i)} evaluates row i)", STACK,
  "rows[:, ib] = x * (self.training[k] * (y - fitted))[:, None]",
  "rows[:, ib] = x * (self.held[k] * (y - fitted))[:, None]"),
 ("gamma_{a,k} score over every row (training mask dropped in rows)", STACK,
  "rows[:, ig] = state.phi * (self.training[k] * (indicator - g))[:, None]",
  "rows[:, ig] = state.phi * (indicator - g)[:, None]"),
 ("drop m_v: A_{beta_k,beta_k} over every row (1 - pi_k factor lost)", STACK,
  "jac[ib, ib] = -(x * (trained * fitted * (1.0 - fitted))[:, None]).T @ x",
  "jac[ib, ib] = -(x * (self.mass * fitted * (1.0 - fitted))[:, None]).T @ x"),
 ("drop m_v: A_{gamma_k,gamma_k} and A_{gamma_k,beta_k} over every row", STACK,
  "                trained, own = self._fold_masses(k)\n                jac[ig, ig]",
  "                trained, own = self._fold_masses(k)\n                trained = self.mass\n                jac[ig, ig]"),
 ("A_{eps,beta_k} over every row (fold mask dropped)", STACK,
  "jac[ie, ib] = own @ (weight[:, None] * dh_db - carrier[:, None] * dq_db)",
  "jac[ie, ib] = self.mass @ (weight[:, None] * dh_db - carrier[:, None] * dq_db)"),
 ("A_{psi,beta_k} over every row", STACK,
  "jac[ip, ib] = own @ dq_db", "jac[ip, ib] = self.mass @ dq_db"),
 ("clip indicator of fold 0 used in every fold (g_bounds)", STACK,
  "dh = -state.inside_bounds * state.clever**2",
  "dh = -states[0].inside_bounds * state.clever**2"),
 ("outer re-shrink indicator dropped", STACK,
  "slope = state.targeted * (1.0 - state.targeted) * state.inside_outer",
  "slope = state.targeted * (1.0 - state.targeted)"),
 ("whole-sample psi replaced by fold-0 mean in pack", STACK,
  "list(np.mean(targeted, axis=0)),",
  "list(np.mean(targeted[np.asarray(folds.assignment) == 0], axis=0)) if not folds.is_single else list(np.mean(targeted, axis=0)),"),
 ("shipped curve psi centring unweighted->fold 0 clever", STACK,
  "np.asarray(clever, dtype=float)[:, j] * residual",
  "np.asarray(clever, dtype=float)[:, j] * residual * 1.0001"),
 ("fold record keyed by position with None filtered (F10)", CT,
  "            outcome_by_fold[fold] = q_diagnostic\n",
  "            if q_diagnostic is not None:\n                outcome_by_fold[len(outcome_by_fold)] = q_diagnostic\n"),
 ("fitted_stack ignores draw", STACK,
  "repeat = result.repeats[0 if draw is None else draw]",
  "repeat = result.repeats[0]"),
 ("per-draw record written after restamp (status = median status)", TM,
  "                    inference=self._draw_inference(\n                        data, estimates, partial(_estimates_of, retarget)\n                    ),",
  "                    inference={k: __import__('dataclasses').replace(v, status='stack_failure_plugin' if any(e.inference=='stack_failure_plugin' for e in [estimates[k]]) else v.status) for k, v in self._draw_inference(data, estimates, partial(_estimates_of, retarget)).items()},"),
 ("restamp removed from median_estimates", INF,
  "    per_repeat = restamp_parameter_statuses(per_repeat)\n", "\n"),
 ("restamp over every status (fit-status guard dropped)", INF,
  "        if not fit_level <= {\"influence_curve\"}:\n            continue\n", "\n"),
 ("shipped_se from the stacked curve (no _SHIPPED switch)", CT,
  "        if _SHIPPED.get() or not per_arm_parametric_support(self, data).admitted:",
  "        if not per_arm_parametric_support(self, data).admitted:"),
 ("each draw reuses the first draw's stack report", CT,
  "        return stack_report(stack, arms)\n\n    def _corrections(",
  "        global _CACHED\n        try:\n            return _CACHED\n        except NameError:\n            _CACHED = stack_report(stack, arms)\n            return _CACHED\n\n    def _corrections("),
 ("fold cap removed", CT,
  "        if folds > MAX_STACK_FOLDS or smallest < MIN_STACK_FOLD_ROWS:",
  "        if False:"),
 ("cross-fit binary-outcome restriction removed", CT,
  "        if data.family != \"binomial\":\n            return SupportVerdict(\n                False,\n                \"cross_fit\",",
  "        if False:\n            return SupportVerdict(\n                False,\n                \"cross_fit\","),
 ("in-sample V=1 training mask = 1 - held", STACK,
  "self.training = held if n_folds == 1 else 1.0 - held",
  "self.training = 1.0 - held"),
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
        print(f"[{i}] {status}: {name}\n    " + "\n    ".join(tail), flush=True)
    finally:
        path.write_text(src)
